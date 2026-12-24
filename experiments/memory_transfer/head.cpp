// clang++ -O3 -std=c++17 -mcpu=apple-m1 head.cpp
// One process per representation. Reads the local, little-endian study format.
#include <algorithm>
#include <arm_neon.h>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <libproc.h>
#include <stdexcept>
#include <sys/resource.h>
#include <unistd.h>
#include <vector>
using std::vector;
using u64 = unsigned long long;
constexpr int rows=2048;
using Clock=std::chrono::steady_clock;

static rusage_info_v6 counters() {
    rusage_info_v6 r{};
    if(proc_pid_rusage(getpid(),RUSAGE_INFO_V6,(rusage_info_t*)&r))
        throw std::runtime_error("macOS counter unavailable");
    return r;
}

template<typename T> static void read_vec(std::ifstream& f, vector<T>& x) {
    f.read(reinterpret_cast<char*>(x.data()),x.size()*sizeof(T));
    if(!f) throw std::runtime_error("short input");
}
static float scale(const float* p,int n,int limit) {
    float a=1.e-12f;
    for(int i=0;i<n;++i) a=std::max(a,std::abs(p[i]));
    return a/limit;
}
static int quant(float x,float s,int limit) {
    return std::clamp(int(std::round(x/s)),-limit,limit);
}

struct Matrix {
    int in,out,bits;
    vector<float> fp,bias,scales;
    vector<int8_t> packed;
    Matrix(std::ifstream& f,int cols,int n,int precision,bool has_bias=true):
        in(cols),out(n),bits(precision),bias(has_bias?n:0) {
        if(bits==32) {
            fp.resize(in*out);
            read_vec(f,fp);
        } else {
            vector<float> row(in);
            int limit=bits==4?7:127;
            scales.resize(out);
            packed.resize(in*out*bits/8);
            for(int i=0;i<out;++i) {
                read_vec(f,row);
                float s=scales[i]=scale(row.data(),in,limit);
                for(int j=0;j<in;++j) {
                    int v=quant(row[j],s,limit);
                    if(bits==8) packed[i*in+j]=v;
                    else {
                        // Low nibble is even column, high nibble odd.
                        int p=(i*in+j)/2;
                        packed[p]=int8_t(uint8_t(packed[p])|((v&15)<<(4*(j%2))));
                    }
                }
            }
        }
        if(has_bias) read_vec(f,bias);
    }
    size_t bytes() const { return packed.size()+4*(fp.size()+scales.size()+bias.size()); }

    void apply(const float* x,float* y) const {
        if(bits==32) {
            for(int i=0;i<out;++i) {
                float32x4_t sum=vdupq_n_f32(0);
                const float* p=fp.data()+in*i;
                for(int j=0;j<in;j+=4)
                    sum=vfmaq_f32(sum,vld1q_f32(x+j),vld1q_f32(p+j));
                y[i]=vaddvq_f32(sum)+(bias.empty()?0:bias[i]);
            }
            return;
        }
        int8_t input[384];
        float sx=scale(x,in,127);
        for(int j=0;j<in;++j) input[j]=quant(x[j],sx,127);
        for(int i=0;i<out;++i) {
            int32x4_t sum=vdupq_n_s32(0);
            const int8_t* p=packed.data()+in*i*bits/8;
            if(bits==8) {
                for(int j=0;j<in;j+=16)
                    sum=vdotq_s32(sum,vld1q_s8(input+j),vld1q_s8(p+j));
            } else {
                for(int j=0;j<in;j+=16) {
                    int8x8_t a=vld1_s8(p+j/2);
                    int8x8_t low=vshr_n_s8(vshl_n_s8(a,4),4);
                    int8x8_t high=vshr_n_s8(a,4);
                    int8x8x2_t z=vzip_s8(low,high);
                    sum=vdotq_s32(sum,vld1q_s8(input+j),vcombine_s8(z.val[0],z.val[1]));
                }
            }
            y[i]=float(vaddvq_s32(sum))*sx*scales[i]+(bias.empty()?0:bias[i]);
        }
    }
};

static void normalize(float* p) {
    float len=std::sqrt(p[0]*p[0]+p[1]*p[1]+p[2]*p[2]);
    for(int i=0;i<3;++i) p[i]/=std::max(1.e-12f,len);
}

static void cross(const float* x,const float* y,float* z) {
    for(int j=0;j<3;++j) z[j]=x[(j+1)%3]*y[(j+2)%3]-x[(j+2)%3]*y[(j+1)%3];
}

struct Decision {
    int d;
    bool llg;
    Matrix start,drive,feedback,read;
    Decision(std::ifstream& f,int w,bool spin,int bits):
        d(w),llg(spin),start(f,16,w,bits),drive(f,16,w,bits),
        feedback(f,w,w,bits,false),read(f,w,16,bits) {}
    size_t bytes() const {return start.bytes()+drive.bytes()+feedback.bytes()+read.bytes();}
    int run(const float* x,float* out) const {
        float m[384],field[384],h[384];
        start.apply(x,m);
        drive.apply(x,field);
        for(int j=0;j<d;j+=3) normalize(m+j);
        for(int tick=0;tick<3;++tick) {
            feedback.apply(m,h);
            for(int j=0;j<d;++j) h[j]=std::tanh(field[j]+h[j]);
            if(llg) {
                for(int j=0;j<d;j+=3) {
                    float a[3],b[3];
                    cross(m+j,h+j,a);
                    cross(m+j,a,b);
                    for(int k=0;k<3;++k) m[j+k]-=.25f*(a[k]+b[k]);
                    normalize(m+j);
                }
            } else {
                for(int j=0;j<d;++j) m[j]+=.25f*(h[j]-m[j]);
            }
        }
        read.apply(m,out);
        return std::max_element(out,out+16)-out;
    }
};

int main(int argc,char** argv) {
    if(argc!=6) return 1;
    std::ifstream f(argv[1],std::ios::binary);
    int w=std::stoi(argv[2]),bits=std::stoi(argv[3]);
    if((w!=96&&w!=384)||(bits!=32&&bits!=8&&bits!=4)) return 2;
    vector<float> x(rows*16),out(rows*16);
    read_vec(f,x);
    Decision net(f,w,std::string(argv[4])=="llg",bits);
    if(f.peek()!=EOF) return 3;
    volatile u64 check=0;
    for(int pass=0;pass<6;++pass) {
        auto before=counters();
        auto start=Clock::now();
        for(int i=0;i<rows;++i) check+=net.run(x.data()+16*i,out.data()+16*i);
        auto stop=Clock::now();
        auto after=counters();
        if(pass) std::printf("%zu %llu %llu %llu %llu %llu\n",net.bytes(),
            (u64)std::chrono::duration_cast<std::chrono::nanoseconds>(stop-start).count(),
            after.ri_energy_nj-before.ri_energy_nj,after.ri_phys_footprint,
            after.ri_instructions-before.ri_instructions,(u64)check);
    }
    std::ofstream dest(argv[5],std::ios::binary);
    dest.write(reinterpret_cast<char*>(out.data()),sizeof(float)*out.size());
    return !dest;
}
