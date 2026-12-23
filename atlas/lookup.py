"""Edition-pinned, read-only ASI Stack discovery. Python 3.9+, no dependencies."""
import argparse, base64, hashlib, math, json, re, sys, unicodedata
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

PIN = {}

def fold(s):
    return ' '.join(unicodedata.normalize('NFKC',s).lower().split())

def shard(s,mod=256):
    n=0
    for c in fold(s):n=(n*31+ord(c))%mod
    return '%02x'%n

def words(s):
    return ' '.join(re.findall(r'\d+(?:\.\d+)?|[^\W\d_]+',fold(s)))

def passage_limit(text,rows,basis,asks,load):
    """Keep both readings. Explain a measurement gap only for a matching premise."""
    mask=0
    for row in rows[:2]:
        if row[3]=='Passage':mask|=basis.get(row[0],0)
    if not mask or re.search(r'\b(?:how (?:do|would|can|should|could) (?:i|we|you) (?!prove|know|conclude)|where (?:is|do|can)|design a|plan a|how to|how should|what would|what if|suppose|practice exercise|exercise file|worksheet|download|find the|show me the)\b',text):
        return
    def hit(p):
        return re.search(r'(?:^| )('+p+')',text)
    for n,ask in enumerate(asks):
        if not hit(ask):continue
        for flag,terms,notice in load(n):
            if mask&flag and all(hit(p) for p in terms):return notice


def evidence_request(query,intent,full):
    """Separate an introductory assertion from a self-contained request.

    Do not strip a condition, a previous question, or the antecedent of
    a follow-up. Use this scope for evidence notices and their related reading.
    """
    parts=re.split(r'(?<=[.!?])\s+',query)
    if len(parts)!=2 or parts[0].endswith('?'):return full
    intro,request=map(words,parts)
    if not re.search(r'(?:^| )('+intent['roles']['assertion']+r')(?= |$)',intro):return full
    if re.match(r'(if|when|given|assume|suppose|unless|under|in this|for this|without) ',intro):return full
    if not re.match(r'(?:who|what|which|when|where|can|could|would|will|should|did|does|do|how|have|has|are|is|was|were|show|give|find) ',request):return full
    if len(request.split())<7:return full
    tail=re.sub(r'^(?:is|are|was|were) there ','',request)
    if re.search(r'\b(?:it|its|they|them|that|those|this|these|there|same|such|instead|above|former|latter)\b',tail):return full
    return ' '.join(intent['variants'].get(w,w) for w in request.split())


def field_request(text):
    """Only load the field study rules for observed outcomes with a condition."""
    return (re.search(r'\b(how many|how often|how long|what (?:fraction|share|percentage|proportion|was)|did|were|could the)\b',text)
        and re.search(r'\b(?:before|after|without|with|when|once|within|excluding|by|among|still|on their own|than|spent|per|hours|including|while|actually|instead|stopped|prior to|minutes|turn(?:ed)? off)\b',text))


def field_notice(text,rules,existing):
    """Read the action before an exclusion. A person mentioned there need not be the actor."""
    def hit(pattern,s=text):
        return re.search(r'(?:^| )('+pattern+r')(?= |$)',s)
    if hit(rules['reject']):return
    main=re.split(' excluding | except for | not counting ',text)[0]
    machine=hit(rules['machine'],main)
    person=hit(rules['human'],main)
    if machine and (not person or machine.start()<person.start()):
        if (main!=text or hit('no [a-z]+ was assigned|with no [a-z]+ assigned')) and hit('drop|dropped|failed|lost|disconnect[a-z]*|cancel[a-z]*',main):
            return 'No runtime failure count is established here. Trace each eligible operation to its termination event. Separate system failures from user cancellations and unresolved cases before counting losses.'
        return
    if not person and not hit('staff hours|labor|labour'):return
    if hit('rerout[a-z]*|redirect[a-z]*|reassign[a-z]*') and hit('sooner|faster|earlier|saved'):
        return 'No field result establishes either the rate of changed assignments or their time benefit. Log eligible decisions and actual changes by the responsible operators. Compare arrival times with a matched unchanged route under the same conditions. An earlier arrival alone cannot establish the effect of reassignment.'
    if existing:return
    options=[(k,notice) for k,patterns,notice in rules['observations'] if all(hit(p) for p in patterns)]
    if [k for k,_ in options]==['duration','completion']:options.pop()
    if len(options)!=1:return
    kind,notice=options[0]
    extra=next((s for k,p,s in rules['situations'] if k==kind and hit(p)),None)
    controls=[s for p,s in rules['controls'] if hit(p)]
    if kind=='duration':controls.extend(s for p,s in rules['duration'] if hit(p))
    return ' '.join(s for s in [notice,extra,*controls] if s)


def cohort_notice(text,policy):
    """Combine only compatible human outcomes and actual sampling conditions."""
    if not policy:return
    def hit(pattern):
        return re.search(r'(?:^| )('+pattern+r')(?= |$)',text)
    if not hit(policy['ask']) or not hit(policy['people']) or hit(policy['exclude']):return
    events=[(k,s) for k,p,s in policy['events'] if hit(p)]
    if not events:return
    event,notice=events[0]
    if any(k!='performance' for k,_ in events[1:]):return
    conditions={k:s for k,p,s in policy['conditions'] if hit(p)}
    if event=='retention' and not hit('skills?|knowledge|ability|abilities|proficiency|competence|memory|training'):return
    if event=='reversal' and not hit('changed? (?:their )?minds?|after|following|once|upon'):return
    if event=='effort' and hit('saves?|saved|faster|slower|waiting|reduced?|extra|savings'):return
    if event in ('performance','detection') and not conditions:return
    if event=='performance' and hit('how long|how much|time to|faster|slower|first (?:try|attempt)|working alone'):return
    if event=='effort':conditions.pop('before',None)
    if 'delay' in conditions or event=='retention':
        intervals=re.findall(r'(?:^| )('+policy['interval']+r')(?= |$)',text)
        if event=='retention':conditions.pop('delay',None)
        if len(intervals)==1:
            conditions['delay']='Use a follow-up interval of '+intervals[0]+'. Immediate scores cannot establish delayed performance.'
    return ' '.join([notice,*conditions.values()])


def observation_record(text, rules):
    """A personal record needs a matching subject, observation and context."""
    def hit(pattern):
        return re.search(r'(?:^| )('+pattern+r')(?= |$)',text)
    if hit(rules['exclude']) or not hit(rules['ask']):return
    contexts={k for k,v in rules['contexts'].items() if all(map(hit,v))}
    found=[notice for kind,tests,notice in rules['records']
           if kind in contexts and all(map(hit,tests))]
    if len(found)==1:return found[0]


def operating_notice(text, design):
    """A rate needs a unit and an operating context. Decline competing quantities."""
    policy=(design or {}).get('operating')
    if not policy:return
    def matches(pattern):
        return re.search(r'(?:^| )('+pattern+r')(?= |$)',text)
    if not matches(policy['ask']) or not matches(policy['observed']) or matches(policy['exclude']):return
    choices=[notice for tests,notice in policy['measures'] if all(matches(p) for p in tests)]
    if len(choices)==1:return choices[0]


def design_notice(text, design, reason, direct):
    """Keep a specific source limit. Otherwise join the observation to its conditions."""
    if not design:return reason
    def fits(tests):
        return all(re.search(r'(?:^| )('+t+r')(?= |$)',text) for t in tests)
    def match(slot):
        for tests,action in design.get(slot,()):
            if fits(tests):
                return action
    paired=match('paired')
    if paired:return design['intro']+' '+paired
    # Keep the observation and its sampling condition together. Neither
    # half by itself should override a source-specific explanation.
    measure=match('measures')
    qualifier=match('qualifiers') if measure else None
    if qualifier:return ' '.join((design['intro'],measure,qualifier))
    outcome=match('contrasts')
    if reason and not (direct and outcome):return reason
    outcome=outcome or match('outcomes')
    if not outcome:return reason
    condition=match('conditions')
    return ' '.join(s for s in (design['intro'],outcome,condition) if s)


def measurement_plan(query,policy):
    """Extract an embedded outcome or a qualified follow-up, then design its test."""
    if not policy or len(query)>360:return
    raw=fold(query).replace('×','x').replace('’',"'")
    if re.search(policy['unsafe'],raw):return
    parts=re.split(r'[.!?] +',raw)
    if len(parts)>2 or '? ' in raw:return
    def clean(s):
        return ' '.join(re.findall(r"[a-z]+(?:'s)?|[0-9]+(?:[.][0-9]+)?[%x]?",s))
    def match(pattern,s):
        return re.search('(?:^| )('+pattern+')(?= |$)',s)
    ask=clean(parts[-1])
    if not re.match(policy["ask"],ask) or not match(policy["outside"],ask) or match(policy["newSubject"],ask):return
    before=clean(parts[0]) if len(parts)==2 else ''
    lead=re.sub(policy['attribution'],'',before)
    embedded=re.search(r'\b(?:'+policy['embed']+')',ask)
    reference=match(policy['refer'],ask)
    bounds=''
    if lead and reference and match(policy['amount'],lead):
        rest=ask[reference.end():].strip()
        split=match(policy['qualify'],rest)
        if not split:return
        bounds=rest[split.start(1):]
        outcome=lead
    elif embedded:
        outcome=ask[embedded.end():]
    else:return
    if not 4<=len(outcome.split())<=24 or len(bounds.split())>20:return
    if bounds and len(bounds.split())<3:return
    if match(policy['personal'],outcome+' '+bounds):return
    def select(rules,text):
        return next((action for terms,action in rules if all(match(p,text) for p in terms)),None)
    # A pronoun can refer to a population introduced in the first sentence.
    context=before if before and not bounds and match(policy['context'],outcome) else ''
    action=select(policy['rules'],outcome)
    if context and (not action or re.match(r'^(?:they|it|that|this|these|those) ',outcome)):
        action=select(policy['rules'],context+' '+outcome)
    if not action:return
    control=select(policy['control'],bounds or outcome)
    result=[policy['prefix']+' (“'+outcome+'”).',action]
    if bounds:result.append('Apply the stated condition (“'+bounds+'”) to the comparison.')
    if control:result.append(control)
    return ' '.join(result)


def subject_boundary(text,last,roles):
    """An ambiguous actor needs a matching outcome and a corroboration request."""
    if not roles or 'studySubjects' not in roles:return
    def find(pattern,s):
        return re.search('(?:^| )('+pattern+')(?= |$)',s)
    if not find(roles['externalCheck'],last):return
    if re.search(r'^(?:how (?:should|can|would|could|do) (?:i|we)|design|plan|suppose|what if) ',last):return
    hits=[r for r in roles['studySubjects'] if find(r['subject'],text)
          and find(r['outcome'],text) and find(r['question'],last) and not find(r['exclude'],text)]
    if len(hits)!=1:return
    rule=hits[0]
    parts=[rule['reason']]
    for pattern,advice in rule['conditions']:
        match=find(pattern,last)
        if match:parts.append(advice.replace('{}',match[1]))
    return ' '.join(parts)


def study_frame(query,frame):
    """Keep only complete, bounded measurement spans from a reported claim."""
    if not frame:return
    raw=fold(query).replace('×','x').replace('’',"'")
    if re.search(frame['unsafe'],raw):return
    if re.search(frame['reject'],raw):return
    parts=re.split(r'[.!?] +',raw)
    if len(parts)>2:return
    allowed=set(frame['vocabulary'].split())
    def match(kind,text):
        return re.search(r'(?:^| )('+frame[kind]+r')(?= |$)',text)
    def clean(t):
        return ' '.join(re.findall(frame['token'],t))
    def safe(s):
        return all(w in allowed or w.endswith("'s") and w[:-2] in allowed or w.endswith('s') and w[:-1] in allowed or
                   re.fullmatch(frame['number'],w) for w in s.split())
    lead=clean(parts[0])
    request=clean(parts[-1])
    # A follow-up may supply a new outcome. Do not import the setup
    # unless the follow-up actually refers back to it.
    linked=(len(parts)==2 and not re.search(r'\? ',raw) and match('pointer',request)
            and not re.search(frame['newTopic'],request))
    focus=lead if linked and match('signal',lead) else request
    if len(parts)==2 and re.match(frame['locate'],request):
        if match('signal',lead):focus=lead
    # Strip attribution, never an embedded condition or a negation.
    if focus==lead and linked and not re.search(frame['attribution'],lead):
        effect=re.sub(frame['prefix'],'',focus)
    else:
        m=re.search(frame['claim'],focus)
        if m:effect=m[1]
        elif re.match(frame['opening'],focus):effect=focus.split(' ',2)[2]
        else:return
    # Split off attribution between a measurement and its conditions.
    # Keep a complete qualifier through the end of the request.
    clause=request if focus!=request and linked and not re.match(frame['short'],request) else effect
    divider=re.search(frame['interruption'],effect)
    if divider:
        clause=effect[divider.end():]
        effect=effect[:divider.start()]
    bounds=None
    for m in re.finditer(r'\b(?:'+frame['condition']+r') ',clause):
        tail=clause[m.start():]
        if (3<=len(tail.split())<=24 and safe(tail) and
            (clause!=effect or match('signal',effect[:m.start()].strip()))):
            bounds=tail
            if clause==effect:effect=effect[:m.start()].strip()
            break
    if not bounds or not match('signal',effect) or not safe(effect):return
    if not re.search(frame['amount'],effect):return
    if not 2<=len(effect.split())<=15:return
    if effect.split()[-1] in ('a','the','of','at','or','on','with','by','to','per'):return
    action=next((advice for pattern,advice in frame['actions']
                 if re.search(r'(?:^| )('+pattern+r')(?= |$)',effect)),frame['default'])
    return frame['template'].replace('{effect}',effect).replace('{bounds}',bounds).replace('{action}',action)


def repeat_measurements(text,policy):
    """Compose an independent check from observable, contrast and study design."""
    def hits(pattern):
        return re.search(r'(?:^| )('+pattern+r')(?= |$)',text)
    def select(rows):
        return [action for tests,action in rows if all(hits(p) for p in tests)]
    outcomes=select(policy['observables'])
    if not outcomes:return
    conditions=select(policy['conditions'])
    conditions.extend('Document '+requirement+'.' for p,requirement in policy['facets'] if hits(p))
    contrast=hits(policy['contrast'])
    # Retain the existing source-specific notice for an unqualified metric.
    if not conditions and not contrast:return
    parts=[policy['boundary'], *outcomes[:2]]
    if contrast:parts.append(next(iter(select(policy['comparisons'])),policy['difference']))
    return ' '.join(parts+conditions[:2])


def joint_evidence(scope,last,policy):
    """Explain a conjunction only when the reader asks for multiple conditions."""
    if not policy:return None
    # Keep a stated baseline out of an independent follow-up request.
    reference='observables' in policy and re.search(r'\b(?:that|this|those|these|same) (?:result|finding|claim|effect|advantage|bound|outcome|difference)\b',last)
    if not reference and last!=scope and re.match(r'(?:how|what|which|did|was|were|where|has|have) ',last):
        scope=last
    if 'observables' in policy:
        # Do not use a rejected alternative as the requested outcome.
        scope=re.sub(r'\b(?:rather than|instead of) .*?(?=\b(?:on|using|at|under|with|when|for) |$)','',scope).strip()
        scope=re.sub(r'\bonly (?=[0-9]|one |two |three |four |five |six |seven |eight |nine |ten )','',scope)
        scope=re.sub(r'\bexcluding (?=(?:[a-z]+ ){0,2}(?:overlap|duplicates|contaminat|leakage))','filtering ',scope)
    if re.search(r'\b(?:not|rather than|except|excluding|instead of|only|without (?:a |an )?(?:new|fresh|separate|different|changing))\b',scope):
        return None
    if re.search(r'\b(?:who|that) (?:had |already )?(?:completed|finished)\b',scope):
        return None
    # In a timing question the infinitive describes what was timed.
    scope=re.sub(r'\bto (?:finish|complete)\b','',scope)
    # For a repeat study, the measured quantity and the comparison
    # are distinct from whether a second investigator ran the code.
    # Select only editorial text. Never splice a search string into a reply.
    if 'observables' in policy:
        result=repeat_measurements(scope,policy)
        if result:return result
    items=[text for pattern,text in policy['facets']
           if re.search(r'(?:^| )('+pattern+r')(?= |$)',scope)]
    if len(items)<2:return None
    joint=', '.join(items[:-1])+(', and ' if len(items)>2 else ' and ')+items[-1]
    return policy['intro']+' '+joint+'. '+policy['end']


def evidence_prediction(query,model):
    """A prior can suggest a caution or a related reading. It cannot grant support."""
    if not model:return None
    labels=model['labels']
    scores=model['bias'].copy()
    alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
    words=set(re.findall('[a-z]{2,}',query.lower()))
    for entry in model['terms'].split():
        word,vector=entry.split(':')
        if word not in words:continue
        for i in range(0,len(vector),2):
            code=64*alphabet.index(vector[i])+alphabet.index(vector[i+1])
            scores[code//512]+=code%512-256
    a,b=sorted(range(len(scores)),key=lambda k:-scores[k])[:2]
    if scores[a]>=0 and scores[a]-scores[b]>=12:return labels[a]
    return None


def measurement_request(text,last,roles):
    """Distinguish the outcome being requested from a person or service in an example."""
    def has(role,clause=text):
        return re.search(r'(?:^| )('+roles[role]+r')(?= |$)',clause) is not None
    if last.startswith('please '):last=text
    # Responsibility, interpretation and hypothetical harms can mention
    # people or deadlines without asking about measured performance.
    # Ask which quantity and which population the comparison concerns.
    # Absolute dominance can be requested without using "guarantee".
    # Retrieving an exercise or wording a claim is different from
    # asking how people performed on it or generalizing its result.
    if not has('requestOutside') and not has('invariant') and not has('deliveryRate'):
        if has('lessonObject') and has('lessonAction'):return 'method'
        if has('scopeWording') and has('claimObject'):return 'method'
        if has('operationalChoice') and has('resourceGrant'):return 'method'
    if not has('procedure',last) and not has('designRequirement',last):
        # Ask which unit was observed in the request itself. A setup can
        # mention a different experiment, person or machine.
        def asked(key):return has(key,last)
        # A reader may ask who else observed an effect without naming a
        # replication. An outside user or a second vote is insufficient.
        if (asked('originQuestion') and asked('externalEvaluator') and has('observedContrast')
                and not asked('designOnly') and not asked('methodFrame')):return 'externalStudy'
        if (asked('reportedStudy') and not asked('methodFrame') and
                asked('elsewhere') and asked('researchers') and asked('repeatStudy')):return 'externalStudy'
        if asked('sweeping') and asked('inference') and not asked('localCondition'):return 'generalClaim'
        if asked('observedQuestion') and not asked('methodFrame'):
            if asked('respondents') and (asked('testimony') or asked('respondentAction')):return 'participantStudy'
            if asked('fieldObservation') and asked('fieldEvent'):return 'runtimeTrace'
        if (has('finiteSet') and has('localAnalysis') and not has('field')
                and not has('invariant') and not has('sweeping') and not has('retrieve')):return 'method'
        if has('peopleStudy') and has('peopleResult') and has('humanAction'):return 'participantStudy'
        if has('fieldMetric') and has('liveDevice') and has('observation'):return 'runtimeTrace'
        if has('generalLaw') and has('proveLaw') and not has('localCondition'):return 'extrapolation'
        if has('reviewQueue') and has('reviewDelay') and has('past'):return 'participant'
        if has('pairedAssessment') and has('assessedSkill'):return 'participant'
        if has('respondentRating') and has('ratingSubject'):return 'participant'
        if has('measuredClock') and has('clockDevice'):return 'runtime'
        if has('magnitude') and has('observedSetting') and has('errorRate') and has('observedChange'):return 'runtime'
        if has('magnitude') and has('effectSize') and has('attribution') and not has('restricted'):return 'runtime'
        if has('fault') and has('diagnosis') and not has('counterfactual'):return 'runtime'
        if has('morality') and has('proofClaim'):return 'extrapolation'
        if has('observedShare') and has('latentOutcome') and has('detection'):return 'runtime'
        if has('economicOutcome') and has('fieldOrganization') and has('past'):return 'runtime'
        if (has('absoluteOutcome') and has('extrapolate') and has('systemProperty')
                and not has('explanation') and not has('localCondition')):return 'extrapolation'
        if has('past') and has('billingPeriod') and has('serviceCharge'):return 'runtime'
        if has('past') and has('beneficiary') and has('settled'):return 'participant'
        if has('unbounded') and has('dependable') and not has('restricted'):return 'dominance'
        if has('generalErasure') and has('erasureAction') and has('certainty'):return 'dominance'
        if has('operationalTime') and has('fieldIncident') and has('fieldIntervention') and has('deliveryRate'):return 'runtime'
    if (has('localInquiry') and not has('invariant') and not has('retrieve')
            and not re.search(r'\b(?:actual|live|real|measured|participants?|deployed|replication|production)\b',text)):return 'method'
    if has('dominance') and not has('restricted') and not has('explanation') and not has('procedure',last):return 'dominance'
    if has('humanWork') and has('timeRecord') and not has('procedure',last):return 'participant'
    # Distinguish measured resource peaks and end-user outcomes from
    # exercise counts, design capacity and requests for advice.
    if not has('procedure',last) and not has('designRequirement',last):
        if has('capacityRule') and has('capacityUse') and not has('explanation'):return 'dominance'
        if not has('invariant'):
            if has('deliveryRate'):
                if has('unassisted') and has('learnerAction'):return 'participant'
                if has('externalUpdate') and has('updateResult'):return 'runtime'
                if has('actual') and has('workBoundary'):return 'runtime'
            if has('actual') and has('rosterCost') and has('laborDelta'):return 'runtime'
            if has('memoryGauge') and has('memoryScreen') and has('meter'):return 'runtime'
            if has('actual') and has('visibility') and has('persistentWrite') and has('deliveryRate'):return 'runtime'
            if has('elapsedWork') and has('computeStep') and has('runScope') and has('claim'):return 'runtime'
            if has('deliveryRate') and has('fieldPopulation') and has('fieldOutcome'):return 'runtime'
            if has('recommendation') and has('practiceAction') and not has('claim'):return 'method'
    # Select the observed unit before general service or participant cues.
    # Staff minutes per incident belong to the incident log. Staff effort
    # on a task comparison needs a matched observation of the people doing it.
    if (not has('procedure',last) and not has('invariant') and not has('designRequirement',last)
            and not has('investigator') and has('claim')):
        if has('staffDuration') and has('workChange'):
            return 'runtime' if has('operationalTime') else 'participant'
        if has('actual') and has('physicalService') and has('liveDuration'):return 'runtime'
        if has('deliveryPopulation') and has('deliveryRate') and has('delivered'):return 'runtime'
    if has('actual') and not has('procedure',last) and not has('designRequirement',last):
        if has('humanTime') and has('humanWork') and not has('operationalTime') and (has('claim') or has('retrieve') or has('past') or 'paid' in text.split()):return 'participant'
        if has('quantile') or has('fieldBill'):return 'runtime'
    # A stipulated guarantee is an input to a decision. A promise that a
    # policy always succeeds is a different claim, even in the same sentence.
    if not has('procedure',last) and not has('designRequirement',last):
        if has('invariant') and has('exposure'):return 'dominance'
        if has('claim') and has('humanWork') and has('followThrough') and not has('invariant'):return 'participant'
        if has('quantile') and has('customerLoad') and not has('invariant'):
            if has('experiment') and not has('outside'):return 'method'
            return 'runtime'
    if has('rateObservation') and not has('procedure',last) and not has('invariant'):return 'runtime'
    if (has('contractPremise') and not has('absoluteClaim') and not has('retrieve')
            and not has('field') and not has('meter')):return 'method'
    if has('meter') and has('physicalQuantity') and not has('procedure',last):return 'runtime'
    if not has('invariant') and not has('retrieve') and not has('field'):
        if has('designRequirement',last) or has('mechanical'):return 'method'
    if has('field') and has('latencyMetric') and has('claim') and has('service'):return 'runtime'
    if has('localCondition') and not has('broadClaim') and not has('field') and not has('retrieve'):return 'method'
    if (has('interpret',last) and not has('invariant',last) and
            not has('retrieve') and not has('claim',last)):return 'method'
    # The reader can itself be a neural network. Keep bounded questions
    # answerable unless a field result or generalization is requested.
    if (not has('field') and not has('invariant') and not has('retrieve')
            and (has('boundedOutcome') or has('possibility'))):return 'method'
    if (has('localStudy') and has('localAction') and not has('field')
            and not has('invariant') and not has('retrieve')):return 'method'
    if has('procedure',last) and not has('invariant',last) and not has('retrieve',last):return 'method'
    if has('invariant') and not has('explanation'):
        if has('claim') and not has('invariant',last) and re.match(r'(did|has|have|was|were) ',last):
            return None
        return 'general'
    # A universal input constraint need not be a universal claim about the output.
    if not has('invariant') and not has('retrieve') and not has('population'):
        if not has('outside'):
            if has('design') and has('requirement') and not has('claim'):return 'condition'
            if has('counterfactual') and not has('claim'):return 'example'
            if has('learner') and has('mechanism') and not has('claim'):return 'example'
        if has('partial') and not has('service'):return 'example'
    # A simulated policy may prompt a question about actual human effort.
    if (has('actor') and has('past') and not has('scenario') and
            (has('experienceMetric') or has('activeTime'))):return 'participant'
    if has('scenario') and has('decision') and not has('outside') and not has('past'):return 'example'
    if has('conditional') and has('scenario') and not has('outside'):return 'condition'
    if (has('scenario') or has('experiment')) and not has('outside'):return 'example'
    if has('claim'):
        if has('service') and has('energyUnit'):return 'runtime'
        if has('experience') and has('experienceMetric'):return 'participant'
        if has('service') and has('operation') and not has('behavior'):return 'runtime'
        if has('population') and has('behavior'):return 'participant'
    if has('concept') and not has('claim') and not has('device'):return 'concept'
    return None


def companion(q,d,stem,vectors):
    """A learned topic prior can offer context, never change an exact record."""
    prior=d['prior']
    table=prior.get('weights',vectors)
    scores=[0]*len(prior['domains'])
    for t in set(map(stem,q.split())):
        weights=table.get(t,[])
        for j,w in zip(weights[::2],weights[1::2]):scores[j]+=w
    order=sorted(range(len(scores)),key=lambda k:-scores[k])
    a,b=order[:2]
    if scores[a]<9 or scores[a]-scores[b]<4:return None
    domain=prior['domains'][a]
    if domain=='architecture':
        for pattern,key in prior['charts']:
            if re.search(pattern,q):
                return next(r for r in d['activitiesIndex'] if r[0]=='activity:'+key)
        return None
    for pattern,key in prior['refine'].get(domain,[]):
        if re.search(pattern,q):
            domain=key
            break
    return next(r for _,_,r in d['guides'] if r[0]=='guide:'+domain)

def feature_matches(index,terms,features):
    # Count each query term once, even if it supports both facets.
    counts={}
    for t in terms:
        for tag in features.get(t,()):
            key,side=divmod(tag,4)
            n,left,right=counts.get(key,(0,0,0))
            counts[key]=(n+1,left+(side&1),right+(side>>1))
    groups=([],[],[])
    for key,(n,left,right) in sorted(counts.items()):
        if n>=2 and left and right:
            row,length=index['subjects'][key]
            groups[2 if key>=index['contrasts'] else int(key>=index['actions'])].append((n+left*.35+2/length,row))
    return [sorted(group,key=lambda x:-x[0]) for group in groups]


def worked_readings(rows,query,index):
    """Only explanation requests use the alternate heading. Identity is unchanged."""
    rules=index.get('worked')
    if not rules:return rows
    def asks(field):
        return re.search(r'(?:^| )('+rules[field]+r')(?= |$)',query)
    if not asks('explain') or asks('practice'):return rows
    # Keep the original essay and pair it with the calculation for this
    # specific model size. Leave practice, source and chart requests alone.
    comparison=rules.get('comparison')
    if comparison and any(r[0]==comparison['essay'] for r in rows[:2]):
        match=lambda pattern:re.search(r'(?:^| )('+pattern+r')(?= |$)',query)
        # A projection tie concerns the physical arrays. The interactive
        # calculator assumes separate arrays. The essay tests that premise.
        storage=comparison.get('storage')
        if storage and not match(comparison['exclude']) and all(map(match,storage)):
            def open_branch(row):
                if row[0]!=comparison['essay'] or len(row)<8 or len(row[7])!=1:return row
                [(caption,fragment)]=row[7]
                caption=comparison.get('storageTitle',caption)
                base,_,heading=row[2].partition('#')
                return [row[0],caption,base+'#'+fragment,*row[3:7],[[row[1],heading]]]
            rows=list(map(open_branch,rows))
        elif not match(comparison['exclude']) and all(map(match,comparison['requires'])):
            rows=[r for r in rows if r[2]!=comparison['row'][2]]
            slot=next(j for j,r in enumerate(rows[:2]) if r[0]==comparison['essay'])
            essay=rows.pop(slot)
            rows[:0]=[essay,comparison['row']]
    result=[]
    for row in rows:
        if (row[3] in ('Passage','Activity') and '#' in row[2] and
                ((len(row)>8 and row[8] is True) or row[0] in rules['shortcuts'])):
            row=row.copy()
            row[2]+='--worked'
        result.append(row)
    return result


def neighbor_choice(rows,index,state):
    """Keep the lead and all links. Compare only the first ten distinct results."""
    if (not state or not state['norm'] or len(rows)<3 or
        rows[1][3] not in ('Guide','Passage')):return rows
    values=[]
    for row in rows[:10]:
        k=visible_source(row,index,state['locations'])
        values.append(state['scores'].get(k,(0,0)))
    best=max(range(len(values)),key=lambda j:values[j][0])
    if best<2 or rows[best][3] not in ('Passage','Activity','Essay'):return rows
    # Preserve onboarding and avoid swapping one direct reading for another.
    if rows[1][0]=='guide:start' or rows[1][3]==rows[best][3]:return rows
    score,count=values[best]
    # Query length is the sum of squared IDF weights scaled by 8. Votes
    # are scaled by 64. Require a unique winner and a 0.9 cosine-sum lead
    # over the displaced reading, using identical integer arithmetic.
    if count<2 or sum(v==score for v,_ in values)>1:return rows
    if 100*(score-values[1][0])**2<81*64*state['norm']:return rows
    return [rows[0],rows[best],*rows[1:best],*rows[best+1:]]


def profile_choice(scores):
    """Require independent cues and a clear margin before offering a second passage."""
    if not scores:return None
    best=max(scores,key=lambda k:scores[k][0])
    value,count=scores[best]
    runner=max((v for k,(v,_) in scores.items() if k!=best),default=0)
    if count>=3 and value>=512 and value-runner>=320:return best,count
    return None


def task_choice(tags,require_all=False,variants=1):
    """A subject and decision need independent support. Abstain on a tie."""
    counts={}
    for tag in tags:
        k,role=divmod(tag,3)
        counts.setdefault(k,[0,0,0])[role]+=1
    offers=[]
    for k,(subject,decision,context) in counts.items():
        n=subject+decision+context
        if require_all:
            if subject and decision and context and n>=4:offers.append((n,k,n))
        elif subject and decision and n>=3:
            offers.append((2*n+int(context>0)+int(decision>1),k,n))
    if not offers:return None
    top=max(offers)
    if any(score==top[0] and k//variants!=top[1]//variants for score,k,_ in offers):return None
    return top[1]//variants,top[2]


def supported_choice(support):
    """Require separate evidence from reader vocabulary and the source index."""
    scores=sorted(((score,k) for k,(score,n,hits) in support.items() if n>=2 and hits>=2),
                  reverse=True)
    if not scores or scores[0][0]<160:return None
    if len(scores)>1 and scores[0][0]-scores[1][0]<50:return None
    return scores[0][1]


def visible_source(row,index,lookup):
    """Return the actual section shown, including an expanded guide reading."""
    if row[3]=='Guide' and '#reading-' in row[2]:
        pos=int(row[2].split('#reading-')[1])
        group=next(i for i,(_,_,r) in enumerate(index['guides']) if r[0]==row[0])
        return index['members'][group][pos-1]
    return lookup.get(row[2],index['shortcuts'].get(row[0],index['essays'].get(row[0])))


def task_slot(rows,source,n,activity):
    # Keep the leading result. Protect requested artifacts, focused readings
    # and corresponding sections in different editions.
    if any(r[2]==source[2] for r in rows[:2]):return None
    if len(rows)<2:return len(rows)
    second=rows[1]
    # Both receiver guides already summarize several comparisons. Prefer
    # a direct exercise or a strongly identified case over that overview.
    if second[0] in ('guide:receiver','guide:effects') and n<6 and source[3]!='Activity':
        return 2
    fragment=second[2].partition('#')[2]
    if (n<4 or activity and n<5 or second[3] in ('Activity','Kit') or
        fragment.startswith('reading-') and n<5 or fragment and fragment==source[2].partition('#')[2]):
        return 2
    return 1


def phrase_matches(tokens,entries):
    """Return the number and strength of adjacent word pairs in each passage."""
    digits='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
    def value(code):
        a,b,c=map(digits.index,code)
        return (a*64+b)*64+c
    pairs=set(zip(tokens,tokens[1:]))
    scores={}
    for term,code in entries.items():
        if not code:continue
        wanted={2*value(entries[b][:3]) for a,b in pairs if a==term and entries.get(b)}
        wanted.update(2*value(entries[a][:3])+1 for a,b in pairs if b==term and entries.get(a))
        start=3
        while wanted and start<len(code):
            other=value(code[start:start+3])
            size=digits.index(code[start+3])
            start+=4
            if other in wanted:
                for pos in range(start,start+size*3,3):
                    k=value(code[pos:pos+3])
                    hits,weight=scores.get(k,(0,0))
                    scores[k]=(hits+1,weight+1+6/(size+2))
                wanted.remove(other)
            start+=size*3
    return scores


def named_reading(query,pattern):
    """Only a full title or alias may complete the request."""
    if not pattern:return ''
    m=re.fullmatch(pattern,fold(query).rstrip('?!').strip())
    if not m:return ''
    name=m[1].strip(' “"”')
    if len(name.split())>=2 and not re.search(r'[?#:]',name):return name
    return ''


def reading_request(query,rules):
    """Set aside a reading recommendation, never an event or a scope constraint."""
    if not rules:return query
    # A standalone audience or courtesy sentence is separate from the
    # subject. Anchor the complete sentence so an outcome or condition stays.
    if rules.get('framing'):
        pattern=rules['framing']
        lead=re.fullmatch(r'([A-Za-z ]+)[.!?]\s+([\s\S]+)',query)
        if lead and re.fullmatch(pattern,words(lead[1])):return lead[2]
        tail=re.fullmatch(r'([\s\S]+[?!\.])\s+([A-Za-z ]+)[.!]?',query)
        if tail and re.fullmatch(pattern,words(tail[2])):return tail[1]
    pair=re.split(r'(?<=[.!])\s+',query,maxsplit=1)
    if len(pair)!=2:return query
    first,request=pair
    if not re.fullmatch(r"[A-Za-z '’]+[.!]",first):return query
    lead=words(first)
    advice=re.match(rules['advice'],lead)
    if not advice or re.search(rules['keep'],lead):return query
    if not re.fullmatch(rules['reading'],lead[advice.end():]):return query
    subject=words(request)
    if len(subject.split())<5 or re.search(rules['dependent'],subject):return query
    return request


def question_subject(query,intent,full):
    """Ignore a separate conversational introduction or sign-off for sense selection only."""
    parts=re.split(r'[.?!]\s+',query)
    if len(parts)==1:return full
    light=set(intent['broad'].split())|{'and','am'}
    keep={'not','never','no','only','without','real','every','all','actual','observed','measured'}
    core=[]
    for part in parts:
        tokens=[intent['variants'].get(w,w) for w in words(part).split()]
        if any(w not in light or w in keep or w in intent['clarify'] or w in intent['senseForms']
               for w in tokens):core.append(' '.join(tokens))
    return core[0] if len(core)==1 else full


def meaning_subject(text,intent):
    """Find one complete glossary expression inside a request for its meaning.

    Remove only the conversational frame. A second object, a measurement
    or an extra qualifier belongs to the question and rules out this shortcut.
    """
    frame=intent['ambiguity'].get('framing')
    if not frame:return None
    parts=text.split()
    if len(parts)>22:return None
    markers=set(frame['mention'].split())
    if not markers.intersection(parts):return None
    light=markers.union(frame['connectors'].split())
    core=[j for j,t in enumerate(parts) if t not in light]
    if not core:return None
    span=' '.join(parts[core[0]:core[-1]+1])
    term=intent['senseForms'].get(span,span)
    if term in intent['clarify']:return term
    if term.endswith('s') and term[:-1] in intent['clarify']:return term[:-1]
    return None


def decision_sense(text,intent,contrast=False):
    """An action can qualify an overloaded object. Leave competing pairs unresolved."""
    words=set(text.split())
    if len(words)>16 or re.search(r'\d',text):return None
    cues=intent['ambiguity']
    actions=cues.get('actions',())
    boundary=cues.get('contrasts',len(actions))
    if contrast:
        actions=actions[boundary:]
        specific=words-set(cues.get('frame','').split())
    else:
        actions=actions[:boundary]
        specific=words-set((intent['broad']+' '+cues['light']).split())
    # Literal cues take precedence. A past tense or plural can supply a
    # missing cue, but one word must never fill both roles.
    def forms(word):
        yield word
        if len(word)<5:return
        if word.endswith(('ies','ied')):yield word[:-3]+'y'
        if word.endswith('s'):yield word[:-1]
        for suffix in ('ed','ing'):
            if word.endswith(suffix):
                root=word[:-len(suffix)]
                yield root
                yield root+'e'
    for inflect in (False,True):
        if inflect and len(words)>10:break
        vocabulary={}
        for w in words:
            for form in forms(w) if inflect else (w,):
                vocabulary.setdefault(form,set()).add(w)
        choices=set()
        for sense,objects,verbs in actions:
            a=set().union(*(vocabulary.get(k,()) for k in objects.split()))
            if not a:continue
            b=set().union(*(vocabulary.get(k,()) for k in verbs.split()))
            if not b or len(a|b)<2:continue
            unused=specific-a-b
            if contrast:
                unused.difference_update(cues.get('qualifiers',{}).get(sense,'').split())
            if len(unused)<=(0 if contrast else 1):choices.add(sense)
        if choices:return next(iter(choices)) if len(choices)==1 else None
    return None


def competing_reading(text, intent, fallback):
    """Offer a distinction without replacing the ranked answer or its evidence limit."""
    raw=text.split()
    if len(raw)>18 or any(re.search(r'\d',w) for w in raw):return fallback
    cues=intent['ambiguity']
    words=set(raw)
    light=set((intent['broad']+' '+cues['light']).split())
    # In "does a different X change the result?" qualify X. Likewise
    # "stop increasing X" asks about a resource, not a shutdown policy.
    # With a second concrete subject, leave the original routing intact.
    adjust=set(cues.get('adjust','').split())
    core=words-light-adjust
    if words & adjust:
        core.discard('stop')
        # Some subjects double as conversational words, such as "budget".
        if not core:core=words.intersection(intent['specific'].split())
    if len(core)==1 and (words & adjust or words & {'outcome','result','outcomes','results'}):
        term=next(iter(core))
        if term in intent['clarify']:return term
    # Compound terms can mean something quite different from their parts.
    for key,a,b in cues['pairs']:
        if (words.intersection(a.split()) and words.intersection(b.split()) and
                len(words-light-set(a.split())-set(b.split()))<=1):return key
    for key,pattern in cues['phrases']:
        stripped=re.sub(r'(?:^| )(?:'+pattern+r')(?= |$)',' ',text)
        if stripped!=text and len(set(stripped.split())-light)<=1:return key
    if fallback:return fallback
    # Prefer the one surviving subject of a conversational question.
    # Independent qualifiers make a question more specific. Leave them alone.
    nouns=set()
    other=set()
    for word in raw:
        if word in light:continue
        term=intent['senseForms'].get(word,word)
        if term not in intent['clarify']:
            term=next((stem for stem in (word.removesuffix('s'),word.removesuffix('es'))
                       if stem in intent['clarify']),term)
        if term in intent['clarify']:nouns.add(term)
        else:other.add(word)
    if len(nouns)==1 and len(other)<=1 and not nouns.intersection(intent['broad'].split()):return next(iter(nouns))
    return None


def match_sources(rows,index,lookup,values,preferred,activity,landing):
    """Open a relevant reading or surface a stronger section beside the route.

    Keep requested tools, fixed comparisons and the receiver introductions.
    A marginal match can offer a third reading without replacing either lead.
    """
    if not values:return rows
    pair=rows[:1]
    second=next((r for r in rows[1:] if r[2]!=rows[0][2]),None)
    if second:pair.append(second)
    scores={k:int(v*n**.15+.5) for k,(v,n) in values.items()}
    top=max(scores,key=lambda k:(scores[k],-k))
    ids=[lookup.get(r[2],index['shortcuts'].get(r[0],index['essays'].get(r[0]))) for r in pair]

    # Guide membership refers to source ordinals, never to a shared heading.
    opened=set()
    for j,row in enumerate(pair):
        if row[3]!='Guide' or row[0] in ('guide:receiver','guide:effects'):continue
        i=next(i for i,(_,_,g) in enumerate(index['guides']) if g[0]==row[0])
        members=index['members'][i]
        root,_,fragment=row[2].partition('#reading-')
        old=members[int(fragment)-1] if fragment else None
        eligible=[k for k in members if k not in ids and values.get(k,(0,0))[1]>=2]
        pick=max(eligible,key=lambda k:(scores[k],-k),default=None)
        # If the best source is already visible, its runner-up needs a
        # clear advantage to replace a complementary reading.
        current=scores.get(old,0)
        threshold=max(16,current+18,1.6*current if top in ids else 0)
        if pick is not None and scores[pick]>=threshold:
            pos=members.index(pick)+1
            r=row.copy()
            r[2]=root+'#reading-'+str(pos)
            r[4]=f'Start with passage {pos}. '+index['guides'][i][2][4]
            pair[j]=r
            opened.add(pick)
        elif old is not None:opened.add(old)
    rest=[row for row in rows if all(row[0]!=p[0] for p in pair)]
    gain=scores[top]
    if gain<20:return pair+rest
    # Keep alternative readings available even if the first result already
    # answers a different part of a mixed question.
    candidates=sorted((k for k in scores if scores[k]>=20 and values[k][1]>=2),
                      key=lambda k:(-scores[k],k))[:3]
    sources={k:landing(k) for k in candidates if k not in opened and k not in ids}
    if top not in sources or gain<24:return pair+list(sources.values())+rest
    options=[]
    for j,(row,k) in enumerate(zip(pair,ids)):
        if row[3] not in ('Passage','Essay') or k is None:continue
        if preferred and (j==0 or row[0]==preferred[0][0] or values[top][1]<4):continue
        if not j and (activity or gain<36 or values[top][1]<3):continue
        current=scores.get(k,0)
        if current<26 and gain-current>=14:options.append((gain-current,j))
    if options:
        slot=max(options)[1]
        old=pair[slot]
        pair[slot]=sources.pop(top)
        return pair+[old]+list(sources.values())+rest
    return pair+list(sources.values())+rest


def source_edits(rows, index, lookup, signals, request):
    """Compare one source substitution at a time. Never change a tool or a file."""
    second=next((r for r in rows[1:] if r[2]!=rows[0][2]),None)
    if not second:return []
    pair=[rows[0],second]
    leader=[lookup.get(r[2],index['shortcuts'].get(r[0])) for r in pair]
    sections,ranked,prox,subjects,preferred=signals
    guide=next((j for j,(_,_,g) in enumerate(index['guides']) if any(r[0]==g[0] for r in pair)),None)
    counts={}
    for group in index['members']:
        for k in group:counts[k]=counts.get(k,0)+1
    def strength(k):
        s,n=sections[k]
        return s*n**.15
    best=sorted(sections,key=lambda k:(-strength(k),k))[:3]
    def facts(k):
        if k not in sections:return [0]*8
        return [strength(k),sections[k][1],int(k==best[0]),prox.get(k,(0,0))[0],
                ranked.get(k,0),subjects.get(k,0),
                int(guide is not None and k in index['members'][guide]),counts.get(k,0)]
    context=request+[int(preferred is not None),int(any(r[0]=='parameter-history' for r in pair))]
    proposals=[]
    for k in best:
        if k in leader:continue
        new=facts(k)
        for slot,old in enumerate(leader):
            if pair[slot][3] not in ('Guide','Passage'):continue
            current=facts(old)
            kinds=[int(pair[j][3]==kind) for j in (slot,1-slot) for kind in ('Guide','Passage','Activity')]
            values=context+new+current[:6]+[int(old==preferred and old in sections)]+current[6:]+[slot]+kinds
            values+=[new[j]-current[j] for j in (0,1,3,4,5,6,7)]
            proposals.append((k,slot,[int((x+.5)//1) for x in values]))
    return proposals


def best_edit(policy, proposals):
    """Integer-valued trees trained on generic match features. Ties retain order."""
    limit=policy['margin']
    choice=None
    for k,slot,features in proposals:
        score=policy['bias']
        for tree in policy['trees']:
            while isinstance(tree,list):
                field,threshold,left,right=tree
                tree=left if features[field]<=threshold else right
            score+=tree
        if score>limit:
            limit,choice=score,(k,slot)
            # Require a wider margin before displacing the lead or a stronger
            # source match. Decline a risky win instead of trying a runner-up.
            if (slot==0 or features[13]>features[5]) and score<=policy['protect']:
                choice=None
    return choice


def passage_scores(policy, alphabet, observations):
    """Decode once per question. Internal triples store a feature and split,
    leaf triples a signed change in log odds with 512 units per logit.
    """
    stream=iter(policy['nodes'])
    def read(first):
        field=alphabet.index(first)
        cut=64*alphabet.index(next(stream))+alphabet.index(next(stream))
        if field==63:return cut-2048
        return field,cut,read(next(stream)),read(next(stream))
    trees=[read(first) for first in stream]
    for k,features in observations:
        total=policy['offset']
        for tree in trees:
            while isinstance(tree,tuple):
                field,cut,left,right=tree
                tree=left if features[field]<=cut else right
            total+=tree
        yield k,1/(1+math.exp(-total/512))


def passage_features(index, front, signals):
    """Compare independent types of support without using a destination ID as a feature."""
    sections,ranked,scores,matches,specific,local,prox,tasks,subjects,tags,context,guides,ts,q=signals
    roots={r[0]:s for s,r in guides}
    groups={}
    for j,(_,_,r) in enumerate(index['guides']):
        strength=int(10*roots.get(r[0],0)+.5)
        for k in index['members'][j]:
            count,prior,weight=groups.get(k,(0,0,0))
            groups[k]=count+1,int(prior or r==context),max(strength,weight)
    counts={}
    for tag in tags:
        k,role=divmod(tag,3)
        counts.setdefault(k,[0,0,0])[role]+=1
    fields=[ranked,{k:s*n**.15 for k,(s,n) in sections.items()},
            {k:s*n**.15 for k,(s,n) in specific.items()},local,
            {k:h*w for k,(h,w) in prox.items()},tasks,{k:v for v,k in subjects},
            {k:sum(c) for k,c in counts.items() if c[0] and c[1]}]
    sources=set(front)
    orders=[]
    for field in fields:
        best=sorted(field,key=lambda k:(-field[k],k))[:10]
        sources.update(best)
        orders.append(({k:i+1 for i,k in enumerate(best)},field[best[0]] if best else 0))
    action=int(bool(set(q.split()).intersection(index['selection']['activity'].split())))
    for k in sorted(sources):
        if k>=index['passageCount']:continue
        pos,guide,lead=front.get(k,(-1,0,0))
        x=[int(pos==0),int(pos==1),guide,lead,len(ts),action,*groups.get(k,(0,0,0)),
           scores.get(k,0),matches.get(k,0),sections.get(k,(0,0))[1],specific.get(k,(0,0))[1],
           prox.get(k,(0,0))[0],*counts.get(k,(0,0,0))]
        for field,(order,top) in zip(fields,orders):
            value=field.get(k,0)
            x.extend([int(10*value+.5),order.get(k,11),int(100*value/top+.5) if top else 0])
        yield k,x


def compare_passages(rows,index,lookup,landing,signals,alphabet,preferred):
    """Consider one alternative to an ordinary pair of readings. Keep both originals available."""
    if not rows or 'passageRank' not in index:return rows
    second=next((r for r in rows if r[2]!=rows[0][2]),None)
    if second is None:return rows
    pair=[rows[0],second]
    front={}
    for slot,r in enumerate(pair):
        if r[3] not in ('Guide','Passage') or r[2].endswith('/'):continue
        k=visible_source(r,index,lookup)
        if k is None or k>=index['passageCount'] or k in front:return rows
        front[k]=(slot,int(r[3]=='Guide'),int(bool(preferred and r[2]==preferred[0][2])))
    if not front:return rows
    # Editorial shortcuts include the reader's first exercise and its partner.
    editorial=any(k in front for k in index['shortcuts'].values())
    features=dict(passage_features(index,front,signals))
    estimates=dict(passage_scores(index['passageRank'],alphabet,features.items()))
    rival=max((k for k in estimates if k not in front),key=estimates.get,default=None)
    if rival is None:return rows
    old=min(front,key=lambda k:(estimates[k],-front[k][0]))
    advantage=estimates[rival]-estimates[old]
    if advantage<=.10:return rows
    # Preserve a reading supported by the topic prior or by a matching
    # guide and decision when the rival has none of those signals.
    current,other=features[old],features[rival]
    # A hand-picked pair is a strong prior. Require either a large lead
    # or a clear mismatch between the question and the displaced text.
    # In a mixed pair only a reading can lose its place. Two text
    # fields must each cover at least two additional query terms.
    corroborated=(not current[2] and other[11]>=max(3,current[11]+2)
                  and other[12]>=max(5,current[12]+2) and (not current[5] or other[15])
                  and (current[14]<2 or other[14]) and (not current[7] or other[7]))
    if len(front)==1 and not corroborated:return rows
    if editorial and advantage<=.60 and not corroborated:
        if advantage<=.30 or current[5] or current[11]>=2 or other[11]<2:return rows
    # Keep a focused reading if it names the subject repeatedly and
    # the rival lacks a subject match altogether.
    if current[2] and current[14]>=2 and not other[14]:return rows
    if (current[7] or current[8] and current[15]) and not (other[7] or other[8] or other[15]):return rows
    source=landing(rival)
    pair[front[old][0]]=source
    return pair+rows


def focus_guides(rows,index,lookup,signals):
    """Open a supporting reading only if it adds to the other result."""
    sections,_,_,_,specific,_,prox,_,_,tags,_,_,_,q=signals
    if not rows:return rows
    pair=rows[:1]+[r for r in rows if r[2]!=rows[0][2]][:1]
    if not any(r[3]=='Guide' for r in pair):return rows
    decisions={k//3 for k in tags if k%3==1}
    def score(k):
        v,n=specific.get(k,(0,0))
        return int(v*n**.15+.5)
    for slot,row in enumerate(pair):
        if row[3]!='Guide':continue
        receiver=row[0] in ('guide:receiver','guide:effects')
        if receiver and re.search(r'\b(compare|comparison|both|extra|second|simulation|experiment|projections?|matched|equal|rate|counts?|closures?|\d+)\b',q):continue
        i=next(j for j,(_,_,g) in enumerate(index['guides']) if row[0]==g[0])
        members=index['members'][i]
        old=visible_source(row,index,lookup)
        exclude=visible_source(pair[1-slot],index,lookup) if len(pair)==2 else None
        # A duplicate anchor uses up both choices. Keep the direct
        # link and restore the guide overview if no rival qualifies.
        if old is not None and old==exclude:pair[slot]=index['guides'][i][2]
        choices=sorted((k for k in members if k!=exclude),key=lambda k:(-score(k),k))
        if not choices:continue
        best=choices[0]
        if best==old or specific.get(best,(0,0))[1]<2:continue
        if score(best)<max(14,score(choices[1])+3 if len(choices)>1 else 0):continue
        if old is not None and old!=exclude:
            # Changing a focused reading requires a new action, a new
            # matching phrase, or support missing from both text fields.
            if score(best)<score(old)+3:continue
            if old in decisions and best not in decisions:continue
            if not (best in decisions and old not in decisions or
                    best in prox and old not in prox or
                    old not in specific and sections.get(best,(0,0))[1]>=3):continue
        pos=members.index(best)+1
        selected=row.copy()
        selected[2]=row[2].partition('#')[0]+f'#reading-{pos}'
        selected[4]=f'Start with passage {pos}. '+index['guides'][i][2][4]
        pair[slot]=selected
    return pair+[r for r in rows if all(r[0]!=item[0] for item in pair)]


def explicit_comparison(q,d):
    """Only one destination may satisfy the family, component and action."""
    matches={name for *patterns,name in d['prior'].get('comparisons',[])
             if all(re.search(r'\b(?:'+pattern+r')\b',q) for pattern in patterns)}
    return next(iter(matches)) if len(matches)==1 else None


def comparison_reading(rows,d,raw,terms,postings,alphabet):
    """Offer a relevant explanation without dropping an explicitly requested tool."""
    if not rows:return rows
    second=next((r for r in rows if r[2]!=rows[0][2]),None)
    if not second:return rows
    pair=[rows[0],second]
    destinations={r[2] for r in pair}
    essays=[r for r in pair if r[3]=='Essay']
    charts=[r for r in pair if r[3]=='Activity' and '/architecture/' in r[2]]
    summaries=[r for r in pair if r[2].endswith(('#parameter-history','#parameter-history-reader'))]
    overview=bool(charts or summaries or essays)
    if not overview and any(r[3] not in ('Guide','Passage') for r in pair):return rows
    q=words(raw)
    if not overview and re.search(r'\b(plot|chart|graph|sliders?|adjust|vary|interactively|filter|toggle|drag|axes|horizontal|vertical|source|sources|data|citation|citations|provenance)\b',q):return rows
    # Choosing a plot or tracing the source data is a different task from
    # interpreting the plotted value. These routes already exist in the index.
    if re.search(r'\b(plot|chart|graph|sliders?|adjust|vary|interactively|filter|toggle|drag|axes|horizontal|vertical)\b',q):
        name=next((k for rule,k in d['prior']['charts'] if re.search(rule,q)),None)
        control=next((r for r in d['activitiesIndex'] if r[0]=='activity:'+str(name)),None)
        if control and control[2] not in destinations:return [control,(essays or summaries or pair)[0]]+rows
        if control:return rows
    if re.search(r'\b(source|sources|data|citation|citations|provenance)\b',q) and re.search(r'\b(reuse|cite|trace|origin|timeline|diagram|diagrams)\b',q):
        evidence=next(r for _,_,r in d['architecture'] if r[0]=='architecture:reading-and-reusing-the-evidence')
        if evidence[2] not in destinations:return [pair[0],evidence]+rows
    # A model code or a repeated-layer diagram can be specific even without a family name.
    # A named family, a component and an operation together can identify a
    # worked example more precisely than a chart or a family overview.
    matched=explicit_comparison(q,d)
    if matched:
        passage=next(r for _,_,r in d['architecture'] if r[0]=='architecture:'+matched)
        if passage[2] in destinations:return rows
        return [pair[0],passage]+rows
    if not overview or not terms.intersection(d.get('modelFamilies',[])) or not postings:return rows
    if not essays and not charts and len(summaries)<2:return rows
    if len(charts)==1 and charts[0][2].endswith('#catalog'):return rows
    # The cache slider exercises only the two 27B checkpoints. The 12B
    # calculation belongs beside the worked account in the reader.
    if charts and summaries and charts[0][2].endswith('#memory') and summaries[0][2].endswith('#parameter-history-reader'):
        if re.search(r'\bgemmas?\b',q) and re.search(r'\b12 bs?\b',q):
            reading=next(r for _,_,r in d['architecture'] if r[0]=='architecture:can-the-same-diagram-use-a-different-cache')
            return [summaries[0],reading]+rows
        if terms.intersection(('memory','cach','byte','byt','gib','mib','size','pric','cost')):return rows

    labels=re.findall(r'[a-z]+\d+(?:\.\d+)?[a-z]*|\d+(?:\.\d+)?[a-z]*',raw.lower())
    mixed=[w for w in labels if re.search('[a-z]',w)]
    # The digits inside a size label are not a separate layer count.
    numbers={w for w in labels if w[0].isdigit() and w not in mixed}
    keys={w for w in terms if not w[0].isdigit() or w in numbers}
    scores={}
    for word in keys.union(mixed):
        code=postings.get(word,'')
        for pos in range(0,len(code),2):
            j=alphabet.index(code[pos])
            total,count=scores.get(j,(0,0))
            scores[j]=(total+alphabet.index(code[pos+1]),count+1)
    if not scores:return rows
    j=max(scores,key=lambda k:(scores[k],-k))
    total,count=scores[j]
    if j>=len(d['architecture']) or count<4 or total<(60 if mixed else 100):return rows
    passage=d['architecture'][j][2]
    if passage[2] in destinations:return rows
    if essays:return [essays[0],passage]+rows
    if charts:pair[1 if pair[0]==charts[0] else 0]=passage
    else:pair[1]=passage
    return pair+rows


def decode_rules(source):
    alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
    decoded=''
    for part in re.finditer(r'[^@]+|@@|@.{4}|@',source):
        token=part[0]
        if token=='@@':decoded+='@'
        elif token.startswith('@'):
            a,b,c,n=map(alphabet.index,token[1:])
            start=a*4096+b*64+c
            if start+n+6>len(decoded):raise ValueError('Invalid search reference')
            decoded+=decoded[start:start+n+6]
        else:decoded+=token
    return json.loads(decoded)

def unpack_search(index):
    if 'vocabulary' not in index:return
    if 'postings80' in index:
        groups,keys,names=index.pop('postings80')
        digits='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_!#$%&()*+,./:;=?'
        def number(pair):
            return 80*digits.index(pair[0])+digits.index(pair[1])
        if len(keys)%3 or any(len(g)%2 for g in groups):
            raise ValueError('Truncated section index')
        index['members']=[[number(g[i:i+2]) for i in range(0,len(g),2)] for g in groups]
        index['subjects']=[]
        used=0
        for i in range(0,len(keys),3):
            pair=keys[i:i+2]
            if pair=='~~':
                if used>=len(names):raise ValueError('Missing subject name')
                k=names[used]
                used+=1
            else:k=number(pair)
            index['subjects'].append([k,digits.index(keys[i+2])])
        if used!=len(names):raise ValueError('Unused subject name')
    if 'wire' in index:index['intents'].update(decode_rules(index.pop('wire')))
    if 'routesWire' in index:index.update(decode_rules(index.pop('routesWire')))
    words=index.pop('vocabulary').split()
    def expand(value):
        if isinstance(value,str):
            return re.sub('~(~|[a-z0-9]{2})',lambda m:'~' if m[1]=='~' else words[int(m[1],36)],value)
        if isinstance(value,list):return [expand(v) for v in value]
        if isinstance(value,dict):return {k:expand(v) for k,v in value.items()}
        return value
    index['intents']=expand(index['intents'])
    if 'selection' in index:index['selection']=expand(index['selection'])
    for row in index.get('activitiesIndex',[]):row[4]=expand(row[4])
    for row in index['guides']+index.get('architecture',[]):
        row[0],row[1],row[2][4]=map(expand,(row[0],row[1],row[2][4]))


class Reader:
    choose_source=staticmethod(best_edit)
    match_sources=staticmethod(match_sources)
    def __init__(self,base):
        self.base=base
        self.cache={}
        self.requests=self.bytes=0
    def read(self,path,digest):
        if not digest:raise ValueError('Resource outside edition')
        if path not in self.cache:
            if self.base.startswith(('http://','https://')):
                with urlopen(self.base.rstrip('/')+'/'+quote(path),timeout=12) as f:data=f.read()
            else:data=(Path(self.base)/path).read_bytes()
            self.requests+=1
            self.bytes+=len(data)
            if hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Changed input')
            obj=json.loads(data)
            if obj.get('source_commit',obj.get('book'))!=PIN['book']:raise ValueError('Revision mismatch')
            if path=='explore/seek.json':unpack_search(obj)
            if path.startswith('explore/senses/evidence-') and 'evidenceWire' in obj:
                obj.update(decode_rules(obj.pop('evidenceWire')))
            self.cache[path]=obj
        return self.cache[path]
    def get(self,path):
        k=('s'+shard(path,PIN['sectionBuckets']) if path.startswith('agent/sections/')
           else shard(path,PIN['buckets']))
        index=self.read('explore/integrity/'+k+'.json',PIN['pins'][k])
        key=path
        if 'folders' in PIN and not path.startswith('agent/sections/'):
            folder,_,base=path.rpartition('/')
            if not base.endswith('.json') or folder not in PIN['folders']:
                raise ValueError('Resource outside edition')
            key=str(PIN['folders'].index(folder))+'/'+base[:-5]
        digest=index['entries'].get(key)
        if digest and not path.startswith('agent/sections/') and PIN.get('searchDigest')=='base64':
            digest=base64.b64decode(digest,validate=True).hex()
        return self.read(path,digest)
    def rank(self,q,d,lead,raw=None,related_only=False,basis=None,neighbors=None):
        """Combine cue pairs with capped BM25 postings. Reserve a second angle."""
        def stem(w):
            if len(w)<=4 or w.endswith('ss'):return w
            if w.endswith(('ies','ied')):return w[:-3]+'y'
            return re.sub(r'(?:ing|ed|s|e)$','',w.rstrip('s'))
        terms=set(map(stem,q.split()))
        def cues(group):
            scores=[]
            for a,b,r in d.get(group,[]):
                a,b=a.split(),b.split()
                x,y=terms.intersection(a),terms.intersection(b)
                n=len(x|y)
                if not x:continue
                score=n+len(x)*.35+2/(len(a)+len(b))
                scores.append((score,r))
            return sorted(scores,key=lambda x:-x[0])
        guides=cues('guides')
        essay=cues('architecture')
        model=bool(re.search(r'\b(qwen|gemma|deepseek|ouro|huginn|mamba|rwkv|mla|deltanet)\b',q))
        use_essay=essay and (model or (lead and lead[0][0]=='parameter-history'))
        compare=bool(re.search(r'\b(layer|layers|parameter|parameters|attention|gemma|qwen|deepseek|mamba|expert|experts|moe|loop|depth|width|ouro|huginn|embedding)\b',q))
        content=[stem(w) for w in q.split() if (len(w)>2 or (len(w)==2 and w.isdigit())) and w not in d['stop']]
        cap=8 if related_only else 12
        ts=list(dict.fromkeys(content))[:cap]
        # Reuse the ordinary term shards. Up to two spare positions can
        # carry a short technical name or quantity that BM25 filtered out.
        extra=list(dict.fromkeys(w for w in q.split() if (len(w)==2 or w.isdigit()) and w not in d['stop'] and w not in d['shortStop'] and w not in ts))
        comparisons={}
        readings={}
        registry={}
        specific={}
        tags=[]
        relations=[]
        exercises=[]
        if neighbors is not None:
            forms=set(re.findall('[a-z0-9]{2,}',fold(raw or q)))
            neighbors.update(norm=0,scores={},locations={})
        profiles={}
        support={}
        neighbours={}
        vectors=d['prior']['common'].copy()
        features=d['functionWords'].copy()
        alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
        scores={};matches={};sections={};blocks={}
        for t in ts+extra[:min(2,cap-len(ts))]:
            data=self.get('explore/terms/'+shard(t,d['termBuckets'])+'.json')
            comparisons.update(data.get('comparison',{}))
            entries=data.get('registry',{}).get(t,'')
            for j in range(0,len(entries),3):
                a,b,c=map(alphabet.index,entries[j:j+3])
                k=a*128+b*2+c//32
                score,n=registry.get(k,(0,0))
                registry[k]=(score+c%32,n+1)
            code=data.get('readings',{}).get(t,'')
            for j in range(0,len(code),3):
                a,b,c=map(alphabet.index,code[j:j+3])
                k=a*128+b*2+c//32
                total,n,named=readings.get(k,(0,0,0))
                readings[k]=(total+c%16+6*bool(c&16),n+1,named+bool(c&16))
            votes=data.get('support',{}).get(t,()) if t in ts else ()
            weights=dict(zip(votes[::2],votes[1::2]))
            for k,weight in weights.items():
                total,n,hits=support.get(k,(0,0,0))
                support[k]=(total+10+weight,n+1,hits)
            field=data['specific'].get(t,'')
            for j in range(0,len(field),3):
                a,b,c=map(alphabet.index,field[j:j+3])
                k=a*128+b*2+c//32
                score,count=specific.get(k,(0,0))
                specific[k]=(score+c%32,count+1)
                if t in ts:
                    total,n,hits=support.get(k,(0,0,0))
                    support[k]=(total+2*(c%32)+10*(k in weights),n,hits+1)
            if t not in ts:continue
            if neighbors is not None:
                for word,vector in data.get('neighbors',{}).items():
                    if word not in forms or stem(word)!=t:continue
                    neighbors['norm']+=vector[0]**2
                    for k,weight in zip(vector[1::2],vector[2::2]):
                        total,n=neighbors['scores'].get(k,(0,0))
                        neighbors['scores'][k]=(total+weight,n+1)
            vector=data.get('profiles',{}).get(t,())
            for k,weight in zip(vector[::2],vector[1::2]):
                score,count=profiles.get(k,(0,0))
                profiles[k]=(score+weight,count+1)
            tags.extend(data.get('tasks',{}).get(t,()))
            relations.extend(data.get('relations',{}).get(t,()))
            exercises.extend(data.get('exercises',{}).get(t,()))
            features.update(data['features'])
            if t in data['topics']:vectors[t]=data['topics'][t]
            code=data['entries'].get(t,'')
            neighbours[t]=data['pairs'].get(t,'')
            body=data['sections'].get(t,'')
            local=data['blocks'].get(t,'')
            for j in range(0,len(local),4):
                a,b,c,pos=map(alphabet.index,local[j:j+4])
                block=(a*128+b*2+c//32,pos)
                value,count=blocks.get(block,(0,0))
                blocks[block]=(value+c%32,count+1)
            for j in range(0,len(body),3):
                a,b,c=map(alphabet.index,body[j:j+3])
                k=a*128+b*2+c//32
                value,count=sections.get(k,(0,0))
                sections[k]=(value+c%32,count+1)
            for j in range(0,len(code),3):
                a,b,c=map(alphabet.index,code[j:j+3])
                k=a*128+b*2+c//32
                scores[k]=scores.get(k,0)+c%32
                matches[k]=matches.get(k,0)+1
        local={}
        for (k,_),(s,n) in blocks.items():
            if n>=2:local[k]=max(local.get(k,0),s*n**.15)
        matched={k:s*matches[k]**.65 for k,s in scores.items() if s>=14}
        ranked={k:s/25 for k,s in matched.items()}
        subjects,actions,alternatives=feature_matches(d,terms,features)
        for score,k in subjects:
            boosted=score+min(matched.get(k,0)/55,3)
            ranked[k]=max(ranked.get(k,0),boosted)
        prox=phrase_matches(content,neighbours)
        for k,(hits,w) in prox.items():
            ranked[k]=ranked.get(k,0)+w*.8*hits
        # A matched operation and a separate subject identify a task.
        # File metadata only competes when the reader asks for an artifact.
        tasks={k:s+min(matched.get(k,0)/60,2) for s,k in actions}
        if re.search(r'\b(zip|download|downloadable|archive|script|syntax|checksum|hash|files?|offline|executable|bundle|utility|kit|unpack|contents|install)\b',q):
            for k,description in d['files']:
                tokens=set(description.split())-{'py','zip','experiments','experiment','products','evidenc','registry','lab'}
                overlap=tokens & terms
                if overlap and (len(overlap)>1 or any(len(x)>5 for x in overlap)):
                    tasks[k]=2+len(overlap)+len(overlap)/(len(tokens)+1)
        if tasks:
            best=max(tasks,key=tasks.get)
            ranked[best]=max(ranked.get(best,0),tasks[best]+1)
        candidates=[]
        passage_ids={}
        lookup={} if neighbors is None else neighbors['locations']
        def landing(k):
            width=d['landingBuckets']
            packet=self.get('explore/landing/%02x.json'%(k%width))
            r=packet['rows'][k//width]
            if basis is not None and 'basis' in packet:
                basis[r[0]]=packet['basis'][k//width]
            lookup[r[2]]=k
            return r
        if related_only:
            # A specific exercise may explain a limit. Never turn it into
            # proof of an outcome. Require the same three roles as usual.
            exercise=task_choice(exercises,require_all=True,variants=8)
            if exercise:return [landing(exercise[0])]
            if related_only=='exercise':return []
            # Only show direct passages with several strong matches together.
            # A general topic or a loose collection of hits is insufficient.
            eligible=[k for k,(score,n) in specific.items() if n>=4 and score>=32]
            order=sorted(eligible,key=lambda k:(-specific[k][0],-ranked.get(k,0),k))
            return [landing(k) for k in order[:2]]
        for k in sorted(ranked,key=lambda k:(-ranked[k],k))[:4]:
            r=landing(k)
            candidates.append((ranked[k],r))
            passage_ids[r[2]]=k
        if tasks:
            action=landing(best)
        if use_essay:
            contextual=bool(re.search(r'\b(rolling|sliding|window|latent|mla|grouped|head|heads|ring|slot|cyclic|token|tokens|cache|lookup|formula)\b',q))
            weight=(3.4 if model else (1.8 if compare and not contextual else 0))
            candidates.append((essay[0][0]+weight,essay[0][1]))
            candidates.sort(key=lambda x:-x[0])
        guide=[r for s,r in guides if s>=2.35][:2]
        # The model comparison charts and the explanatory essay can share
        # keywords. Keep controls reachable when the reader wants to compare.
        if use_essay and any(r[0].startswith('activity:') and '/architecture/' in r[2] for _,r in candidates):
            charts=[r for _,r in candidates if '/architecture/' in r[2] and r[3]=='Activity']
            if charts and re.search(r'\b(table|slider|plot|chart|graph|catalog|timeline|mib|gib|fit|rank|ranking|comparison|compare|side by side|swap)\b',q):
                candidates.insert(0,(6,charts[0]))

        hits=[r for _,r in candidates]
        preferred=lead[:1] if lead and (lead[0][3] not in ('Reader','Chapter') or lead[0][0] in ('unit-01','open-research-agenda-and-bibliography-plan')) else []
        if model and preferred and preferred[0][0]!='parameter-history':preferred=[]
        if preferred and len(candidates)>1 and candidates[1][0]>=4.2 and preferred[0][0] not in ('editor-test','parameter-history','notice-skill','notice-budget','last-shift-kit','withdrawal-drill','five-paths'):
            preferred=[]
        if preferred and hits and hits[0][2]==preferred[0][2]:hits=hits[1:]
        context=companion(q,d,stem,vectors)
        def choose(hits):
            if prox:
                k=max(prox,key=lambda j:prox[j][1]*prox[j][0]+ranked[j])
                if prox[k][0]>=2:
                    result=landing(k)
                    hits=[result]+hits
                    if prox[k][0]>=3:return hits+preferred+guide+lead
                    return preferred+hits+guide+lead
            if tasks and (not preferred or not candidates or tasks[best]+1>=candidates[0][0]):
                return preferred+[action]+hits+guide+lead
            # Fill an uncertain second slot. A confident direct passage
            # takes precedence over a general reading on the same topic.
            slot=0 if preferred else 1
            if context and (len(candidates)<=slot or candidates[slot][0]<3 or context[3]=='Activity'):
                # Preserve executable and provenance hits. A topic match alone
                # cannot overrule an explicitly requested action.
                if hits and (hits[0][3] in ('Activity','Study') or hits[0][0].endswith('#withdrawal-drill')):
                    return preferred+hits[:1]+[context]+hits[1:]+guide+lead
                return (preferred or hits[:1])+[context]+hits+guide+lead
            if guide and guides[0][0]>(candidates[0][0] if candidates else 0)+1.5:
                return preferred+guide[:1]+hits+guide[1:]+lead
            if len(hits)>=2 and candidates[1][0]>=2.3:
                return preferred+hits[:2]+guide[:1]+hits[2:]+lead+guide[1:]
            return preferred+hits[:1]+guide[:1]+hits[1:]+lead+guide[1:]

        # Preserve one independent source hit when the topic machinery
        # routes both choices away from a specific passage.
        def original(rows):
            if not rows or not sections:return rows
            ordered=sorted(sections,key=lambda k:(-sections[k][0]*sections[k][1]**.15,k))
            top=ordered[0]
            total,n=sections[top]
            if n<3 or total<26:return rows
            second=next((r for r in rows if r[2]!=rows[0][2]),None)
            pair=rows[:1]+([second] if second else [])
            if any(r[3] in ('Kit','Activity','Essay') or r[0]=='parameter-history' for r in pair):return rows
            if any(top in members for (_,_,g),members in zip(d['guides'],d['members']) if g in pair):return rows
            source=landing(top)
            if source[2] in [r[2] for r in pair]:return rows
            if rows[0][3]!='Passage' or any(rows[0][2]==r[2] for r in preferred):
                if n<4 or total<33:return rows
                return [rows[0],source]+rows
            # Avoid duplicating a passage when it is also the focus of
            # the guide. Keep the direct link and the alternative instead.
            first=passage_ids.get(rows[0][2])
            for (_,_,guide),members in zip(d['guides'],d['members']):
                if guide not in pair:continue
                if first in members and ranked[first]>=max(ranked.get(k,0) for k in members):
                    return [rows[0],source]+rows
                return [source,guide]+rows
            return [source]+rows

        # Offer a guided comparison only when several signals agree. Leave
        # strong phrase matches, tools, and the primary exercise reachable.
        # Attach a section locator after ranking, without mutating the
        # shared guide or changing its canonical address in exact lookup.
        def related(rows):
            """Use independent text hits to find a worked comparison in the second slot."""
            if not sections or not rows:return rows
            other=next((r for r in rows if r[2]!=rows[0][2]),None)
            if not other or any(r[3] in ('Guide','Activity','Kit','Essay') or r[0]=='parameter-history'
                                for r in (rows[0],other)):return rows
            if re.search(r'\b(zip|kit|script|archive|file|lab|download|click|slider|exercise|open|browser|chart|button)\b',q):return rows
            weight=lambda k:sections[k][0]*sections[k][1]**.15
            order=sorted(sections,key=lambda k:(-weight(k),k))[:24]
            total,n=sections[order[0]]
            if n<3 or total<22 or passage_ids.get(other[2]) in order[:2]:return rows
            evidence={k:weight(k)/weight(order[0])/(1+.13*j) for j,k in enumerate(order)}
            cues={r[0]:min(5,s) for s,r in guides}
            best=3
            choice=None
            first=passage_ids.get(rows[0][2])
            for (_,_,g),members in zip(d['guides'],d['members']):
                support=sorted((evidence[k] for k in members if k in evidence),reverse=True)
                if not support:continue
                strength=sum(a*b for a,b in zip(support,(4,3,2,1)))+.65*cues.get(g[0],0)
                if strength>best and any(k in evidence and k!=first for k in members):
                    choice=g
                    best=strength
            return [rows[0],choice]+rows[1:] if choice else rows

        def nearby(rows):
            # The best section and the best paragraph need not agree.
            # Keep a guided route when present, and protect requested tools.
            if not local or len(rows)<2 or preferred or model:return rows
            if re.search(r'\b(zip|kit|script|archive|file|lab|download|click|slider|exercise|open|browser|chart|button|practice|interactive|command|calculator|tool|drill|bundle)\b',q):return rows
            second=next((r for r in rows if r[2]!=rows[0][2]),None)
            if not second or any(r[3] not in ('Passage','Guide') for r in (rows[0],second)):return rows
            def strength(k):
                total,count=sections[k]
                return total*count**.15+local.get(k,0)
            if not sections:return rows
            top=max(sections,key=lambda k:(strength(k),-k))
            if local.get(top,0)<28 or sections[top][1]<3:return rows
            source=landing(top)
            if source[2] in (rows[0][2],second[2]):return rows
            guide=next((r for r in (rows[0],second) if r[3]=='Guide'),None)
            return [guide or rows[0],source]+rows

        def focus(rows):
            result=focus_book(rows)
            if registry:
                # A few shared nouns are weak evidence. Require both term
                # coverage and rare words, and never displace the lead.
                def strength(k):
                    score,n=registry[k]
                    return score*score*n
                best=max(registry,key=lambda k:(strength(k),-k))
                score,n=registry[best]
                # Keep an interactive second result and avoid replacing
                # one precise registry destination with another.
                protected=len(result)>1 and (result[1][3] in ('Activity','Kit') or
                    result[1][2].startswith('/products/evidence-registry/') and '#' in result[1][2] or
                    result[1][8:9]==[True] or result[0][8:9]==[True] and result[1][3]=='Guide')
                empirical=(not re.search(r'\b(?:would|if|should|must|suppose)\b',q) and
                           re.search(r'(?:^| )('+d['intents']['roles']['studyQuery']+r')(?= |$)',q))
                # A request for a reported count can justify pairing a study
                # with its run even when an interactive example also matched.
                if n>=3 and score>=33 and strength(best)>=(3300 if empirical else 8100):
                    row=landing(best)
                    direct=empirical and (score>=45 and '#run-' in row[2] or '#review-' in row[2])
                    if (not protected or direct) and all(r[2]!=row[2] for r in result[:2]):
                        result.insert(1,row)
            # The primary result stays in place. A concrete decision can
            # supply an activity alongside a general explanation. Protect
            # the registry run, named downloads and interactive charts.
            choice=task_choice(exercises,require_all=True,variants=8)
            # A command request can pair instructions with a named study.
            # Keep both study results if the second is also evidence.
            instructions=re.search(r'\b(jq|cli|shell|terminal|command)\b',q)
            if choice and (not any(r[3] in ('Study','Evidence passage') for r in result[:2])
                           or instructions and len(result)>1 and result[1][3]=='Guide'):
                k,_=choice
                if (len(result)<2 or (result[1][3] in ('Guide','Passage','Activity')
                        and not result[1][2].startswith('/architecture/'))):
                    if all(visible_source(r,d,lookup)!=k for r in result[:2]):
                        row=landing(k)
                        if all(r[2]!=row[2] for r in result[:2]):result.insert(1,row)
            # Only move a nearby reading. Preserve the lead, activities,
            # worked answers, comparison tools and all dedicated routes.
            k=supported_choice(support)
            if k is not None:
                unique={r[2]:j for j,r in reversed(list(enumerate(result)))}
                slots=sorted(unique.values())[:4]
                visible=[visible_source(result[j],d,lookup) for j in slots]
                if k in visible[2:] and k not in visible[:2]:
                    second=result[slots[1]]
                    j=slots[visible.index(k)]
                    if (second[3] in ('Guide','Passage') and second[8:9]!=[True]
                            and (second[3]!='Guide' or '#reading-' in second[2])
                            and result[j][3] in ('Guide','Passage')):
                        result.insert(slots[1],result.pop(j))
            return result

        def focus_book(rows):
            result=resolve_sources(rows)
            result=comparison_reading(result,d,raw or q,terms,comparisons,alphabet)
            signals=(sections,ranked,scores,matches,specific,local,prox,tasks,subjects,tags,
                     context,guides,ts,q)
            result=compare_passages(result,d,lookup,landing,signals,alphabet,preferred)
            result=focus_guides(result,d,lookup,signals)
            # A named comparison outside the ordinary chapter packets can
            # supply another reading. Keep the lead and any requested tool.
            order=sorted(readings,key=lambda k:-readings[k][0])
            if order:
                k=order[0]
                score,n,named=readings[k]
                margin=score-(readings[order[1]][0] if len(order)>1 else 0)
                if n>=3 and named>=2 and score>=35 and margin>=8:
                    slot=2 if len(result)>1 and result[1][3] not in ('Guide','Passage') else 1
                    result.insert(slot,landing(k))
            # Keep tools in place. For a tool paired with a passage, swap
            # readings only if the next ranked passage also matches all facets.
            related=task_choice(relations,require_all=True)
            # Keep a model-specific explanation alongside the general
            # passage when the weaker profile suggests a neighboring task.
            specific_essay=(len(result)>1 and result[1][3]=='Essay'
                            and result[1][0].partition(':')[2]==explicit_comparison(words(raw or q),d))
            if not related and not specific_essay and len(result)>=2 and result[1][0]!='parameter-history':
                related=profile_choice(profiles)
            if related:
                k,_=related
                source=lambda row:visible_source(row,d,lookup)
                if all(source(row)!=k for row in result[:2]):
                    if len(result)<2 or result[1][3] in ('Guide','Passage','Essay'):
                        result.insert(1,landing(k))
                    elif (len(result)>2 and result[1][3] in ('Kit','Activity')
                          and result[0][3]==result[2][3]=='Passage' and source(result[2])==k):
                        result[0],result[2]=result[2],result[0]
            return result

        def resolve_sources(rows):
            if alternatives and rows:
                value,route=alternatives[0]
                options=d['activitiesIndex']+[r for _,_,r in d['architecture']+d['guides']]
                alternative=next(r for r in options if r[0]==route)
                # Two generic clues can displace a better result. Require a
                # third and preserve requested files and comparison controls.
                rival=next((r for r in rows if r[2]!=rows[0][2]),None)
                same_chapter=(rival and rows[0][3]==rival[3]=='Passage' and
                              rows[0][2].partition('#')[0]==rival[2].partition('#')[0])
                guarded=rival and (same_chapter or rival[3]=='Kit' or
                                   (rival[0]=='parameter-history' and (model or compare and value<4)) or
                                   (rival[3]=='Activity' and alternative[3]=='Guide'))
                if value>=3 and not guarded and rows[0][3]!='Kit' and alternative[2]!=rows[0][2]:
                    rows=rows[:1]+[alternative]+rows[1:]
            result=[]
            selected=nearby(related(original(rows)))
            companion_ids={passage_ids.get(r[2]) for r in selected[:2] if r[3]=='Passage'}
            for r in selected:
                if r[3]=='Guide':
                    i=next(i for i,(_,_,v) in enumerate(d['guides']) if v[0]==r[0])
                    scores=[ranked.get(k,0) for k in d['members'][i]]
                    best=max(scores)
                    n=scores.index(best)+1 if best>=3 and scores.count(best)==1 else 0
                    # A topic can identify a guide but a different example
                    # inside it. Use the unboosted text to choose the reading.
                    text=[sections.get(k,(0,0))[0] for k in d['members'][i]]
                    first,second=sorted(text+[0],reverse=True)[:2]
                    if first>=14 and first-second>=(5 if n else 1):
                        n=text.index(first)+1
                    # Avoid opening the exact same section on both links
                    # when another passage independently matches the query.
                    members=d['members'][i]
                    if n and members[n-1] in companion_ids:
                        rivals=[(s+local.get(k,0),-j) for j,(k,s) in enumerate(zip(members,text),1)
                                if k not in companion_ids and s>=14 and sections[k][1]>=2]
                        if rivals:n=-max(rivals)[1]
                    # The receiver comparisons belong to the guide introduction.
                    if n and r[0] not in ('guide:effects','guide:receiver'):
                        r=r.copy()
                        r[2]+=f'#reading-{n}'
                        r[4]=f'Start with passage {n}. '+r[4]
                result.append(r)
            activity=bool(set(q.split()).intersection(d['selection']['activity'].split()))
            preference=d['shortcuts'].get(preferred[0][0],-1) if preferred else None
            proposals=source_edits(result,d,lookup,(sections,ranked,prox,dict((k,v) for v,k in subjects),preference),
                                   [len(ts),len(q.split()),int(activity)])
            edit=self.choose_source(d['selection'],proposals)
            if edit:
                k,slot=edit
                pair=[result[0],next(r for r in result if r[2]!=result[0][2])]
                pair[slot]=landing(k)
                result=pair+result
            result=self.match_sources(result,d,lookup,specific,preferred,activity,landing)
            choice=task_choice(tags)
            if choice:
                k,n=choice
                visible=[visible_source(row,d,lookup) for row in result[:2]]
                # Keep a strong direct section link ahead of its guide.
                # Never displace the first result or an unrelated reading.
                if k in visible and (visible[0]==k or n<5 or result[1][3]!='Guide'):return result
                source=landing(k)
                slot=task_slot(result,source,n,activity)
                # A few everyday words should not displace a more specific
                # passage, even if the result opens inside a guide.
                # Exercises have no score in the passage-only text index.
                exercise=source[3]=='Activity' and result[1][3]=='Guide' and n>=5
                if slot==1 and len(visible)>1 and n<6 and not exercise:
                    incumbent=specific.get(visible[1],(0,0))[0]
                    if incumbent>=28 and incumbent>specific.get(k,(0,0))[0]:slot=2
                if slot is not None:result.insert(slot,source)
            return result
        rows=choose(hits)
        pair=[]
        for row in rows:
            if not pair or pair[0][2]!=row[2]:pair.append(row)
            if len(pair)==2:break
        # If a broad topic rule and an independently retrieved section both
        # fit, keep the section reachable. A guide may otherwise hide the
        # strongest lexical result behind a generic exercise.
        direct=candidates[0][1] if candidates else None
        conflict=(preferred and direct and direct[3]=='Passage' and
                  direct[2]!=pair[0][2] and candidates[0][0]>=4)
        if conflict and preferred[0][0]=='parameter-history':
            return focus([direct]+preferred+rows)
        if (not pair or pair[0][0] in ('parameter-history','five-paths') or
            len(pair)>1 and pair[1][3] in ('Kit','Activity','Essay') or
            any(v[0]>=3 for v in prox.values())):
            return focus(rows)
        lexical={r[0]:s for s,r in guides}
        weight=3.5
        choice=None
        for (_,_,guide_row),members in zip(d['guides'],d['members']):
            relevance=sorted((min(6,ranked.get(k,0)) for k in members),reverse=True)
            value=lexical.get(guide_row[0],0)+(1.5 if context==guide_row else 0)
            value+=sum(a*b for a,b in zip(relevance,(.45,.3,.2)))
            if value>weight:
                choice=guide_row;weight=value
        if choice and conflict and candidates[0][0]>weight:
            return focus([direct,pair[0],choice]+rows)
        return focus(pair[:1]+[choice]+rows if choice else rows)
    def search(self,q):
        q=q.strip()
        if not 0<len(q)<=320:raise ValueError('Expected 1–320 characters')
        def simple(x):
            return ' '.join(re.findall(r'[^\W_]+',''.join(c for c in unicodedata.normalize('NFKD',x.lower()) if not unicodedata.combining(c))))
        def address(name):
            items=self.get('explore/addresses/'+shard(name,2048)+'.json')['entries'].get(fold(name),[])
            return [r for r in items if r[0]==name] or items
        if PIN.get('reading'):
            rows=address(q)
            key=fold(q)
            matches=[row for row in rows if key in (fold(row[0]),fold(row[1]))
                     or row[3]=='Claim' and fold(row[0])=='claim:'+key
                     or row[3]=='Kit' and fold(row[1].partition(' · ')[0])==key]
            return matches,'Exact identifiers and full titles only. Use book text search for phrases.'
        m=re.fullmatch(r'(?:arxiv:\s*|https?://(?:www\.)?arxiv\.org/(?:abs|pdf)/)?(\d{4}\.\d{4,5})(v\d+)?(?:\.pdf)?(?:[#?].*)?',q,re.I)
        work,version=m.groups() if m else (re.sub(r'^(https?://(dx\.)?doi\.org/|doi:\s*)','',q,flags=re.I),None)
        def clarify(k):
            slot=self.get('explore/seek.json')['intents']['clarify'].get(k)
            if slot is None:return None
            text,links=self.get(f'explore/senses/{slot}.json')['entries'][k]
            return links,text
        # Paired quotation marks ask for a location. Preserve a nested
        # quotation mark if it belongs to the indexed question itself.
        if (q[0],q[-1]) in [('"','"'),('“','”')] and len(q)>2:
            literal=fold(q[1:-1])
            if literal.endswith('?') and len(literal.split())>=5:
                table=self.get('explore/addresses/'+shard(literal,2048)+'.json')['questions']
                if literal in table:
                    return table[literal],'Question in the text. This locates the wording. Check the passage for evidence.'
        rows=address(work)
        phrase=simple(q)
        if not rows and len(phrase.split())<=5 and not re.fullmatch(r'\S*[:/#]\S*',q):
            rows=address(phrase)
            word=next((w for w in phrase.split() if len(w)>3),None)
            if not rows and word and 1<len(phrase.split())<=15:
                rows=[r for r in address('~'+word) if ' '+phrase+' ' in ' '+simple(r[1])+' ']
        if rows:
            if version and not all(version.lower() in re.split('[, ]',r[4]) for r in rows):
                return rows,'Edition mismatch. '+version+' is not documented as reviewed. Related work only.'
            if re.fullmatch(r'[a-zA-Z]+[?]?',q):
                clarification=clarify(words(q))
                if clarification:return rows,clarification[1]
            return rows,'Exact address or alias. Follow the indicated record.'
        if re.fullmatch(r'\S*[:/#]\S*',q):return [],'No such identifier in this edition.'
        d=self.get('explore/seek.json')
        i=d['intents']
        request=reading_request(q,i.get('referral'))
        if request!=q:return self.search(request)
        t=" ".join(i.get("variants",{}).get(w,w) for w in words(q).split())
        token=re.sub(r'^(tell me about|what about|explain|help with|show me|how about|what is|which|i need help with) (the )?','',t)
        if token in i['clarify']:return clarify(token)
        named=meaning_subject(t,i)
        if named:return clarify(named)
        broad=set(i['broad'].split())
        # Preserve a named phrase and an explicitly indexed plural. A
        # neighboring verb must not split the two nouns into different topics.
        for phrase in i['clarify']:
            if ' ' not in phrase:continue
            outside=(' '+t+' ').partition(' '+phrase+' ')
            if outside[1] and set((outside[0]+' '+outside[2]).split())<=broad:
                return clarify(phrase)
        sense_text=question_subject(q,i,t)
        contrast=decision_sense(sense_text,i,contrast=True)
        if contrast:return clarify(contrast)
        decision=decision_sense(sense_text,i)
        terms=[w[:-1] if w not in i['clarify'] and w.endswith('s') and w[:-1] in i['clarify'] else w for w in sense_text.split()]
        terms=[i['senseForms'].get(w,w) for w in terms]
        topics=[w for w in terms if w in i['clarify']]
        focus=[w for w in topics if w not in broad]
        target=next(iter(focus or [w for w in topics if w in i['specific'].split()] or topics),None)
        # In a short request, a verb can also be a topic. Use the noun
        # after the determiner when the other reading is only boilerplate.
        for a,b in zip(terms,terms[1:]):
            if a in ('a','an','the','my','our') and b in topics and not set(terms)-{b}-broad:
                target=b
        if sense_text==t and target and not set(terms)-{target}-broad:return clarify(decision or target)
        # A lightly qualified noun may have two live readings. Keep the
        # ranked passages in that case and offer a choice alongside them.
        # Explicit evidence boundaries, addresses and models take priority.
        nouns=[b for a,b in zip(terms,terms[1:]) if a in ('a','an','the','my','our','this','that') and b in topics]
        subject=next(iter(nouns),target)
        residual=set(terms)-broad-{subject}
        offer=(subject if subject and len(terms)<=11 and len(residual)<=(2 if nouns else 1) and
               not any(re.search(r'\d',w) for w in terms) and
               (nouns or len(set(focus))<=1) else None)
        matches=lambda a,b:all(re.search('(?:^| )('+s+')',t) for s in (a,b))
        quick={r[0]:r for r in d['quick']}
        # The source may be a simulation while the requested result is an
        # observed service metric. Identify the measurement before excluding
        # conceptual or hypothetical questions.
        scope=evidence_request(q,i,t) if i.get('roles') else t
        evidence_match=lambda a,b:all(re.search('(?:^| )('+s+')',scope) for s in (a,b))
        observed=next((k for k,pattern in i['observations'].items()
                       if evidence_match(pattern,'how (many|much|long|often)|observed|measured|did |what (fraction|share|percentage|rate|was|were)|show me|give (the|me)|pull (the|up)|provide')),None)
        # Apply method qualifiers in the clause asking about replication.
        # A preamble about how to run code need not qualify a later request
        # for an independent observation. Require both cues in that request.
        last=words(re.split(r'[.?!]\s+',q)[-1])
        def exception(label,a=None,b=None):
            if label==observed:return False
            pattern=i.get('exceptions',{}).get(label)
            if (label=='replication' and pattern and re.match(r'(did|has|have|was|were) ',last)
                and all(re.search('(?:^| )('+s+')',last) for s in (a,b))):
                return re.search('(?:^| )(?:'+pattern+')',last)
            return pattern and re.search('(?:^| )(?:'+pattern+')',t if label in ('model','model-name') else scope)
        nonmodel=exception('model') and not exception('model-name')
        limits=[(label,why) for label,a,b,why in i['limits'] if evidence_match(a,b) and not exception(label,a,b)]
        # Require an outcome, a subject and a request for observation together.
        # A bounded comparison can still have a useful local result.
        m=i['measurement']
        requested=None
        if evidence_match(m['ask'],'.') and not evidence_match(m['design'],'.'):
            requested=next((label for label,subject,metric in m['fields'] if evidence_match(subject,metric)),None)
        if requested and not any(k=='replication' for k,_ in limits):
            limits=[(requested,i['scope'][requested])]
        elif not requested and not observed and evidence_match(i['bounded'],'.'):
            limits=[pair for pair in limits if pair[0]=='replication']
        # A method, an implementation detail and an observed effect can
        # share a vocabulary. Prefer the procedure only without a measurement.
        methods=[]
        if (limits or evidence_match(m['design'],m['protocol'])) and not requested and not observed and any(evidence_match(a,b) for a,b in m['study']):
            study=self.get('explore/senses/evidence-methods.json')
            methods=[row for a,b,row in study['related'] if evidence_match(a,b)]
            limits=[]
        purpose=None
        roles=i.get('roles')
        if roles:
            purpose=measurement_request(scope,last,roles)
            # Preserve a more specific bound already identified, including
            # when an incidental word also suggests replication.
            if purpose=='extrapolation':
                purpose='general' if any(k=='universal' for k,_ in limits) else 'dominance'
            if purpose=='externalStudy':
                limits=[('replication','No independent replication of the requested result is established here.')]
            elif purpose=='generalClaim':
                limits=[('universal',i['scope']['universal'])]
            elif purpose in ('participantStudy','runtimeTrace') and not evidence_match(roles['investigator'],'.'):
                label='participant' if purpose=='participantStudy' else 'runtime'
                limits=[(label,i['scope'][label])]
            elif purpose=='method':
                limits=[]
            elif purpose=='dominance' and not any(k=='replication' for k,_ in limits):
                limits=[('universal',i['scope']['universal'])]
            elif purpose=='general' and any(k=='universal' for k,_ in limits):
                limits=[pair for pair in limits if pair[0]=='universal']
            elif purpose in ('participant','runtime') and not any(k=='replication' for k,_ in limits):
                limits=[(purpose,i['scope'][purpose])]
            elif purpose in ('example','concept','condition') and not observed:
                limits=[(k,v) for k,v in limits
                        if k=='replication' or (k=='universal' and purpose!='condition')
                        or (k=='participant' and purpose=='concept')
                        or (k=='runtime' and purpose!='concept')]
        record=None
        if (i.get('recordTrigger') and not methods and not any(k in ('replication','universal') for k,_ in limits)
                and re.search(r'(?:^| )('+i['recordTrigger']+r')(?= |$)',words(q))):
            record=observation_record(words(q),self.get('explore/senses/evidence-records.json'))
            if record and not limits:return [],record
        # A reader can ask for a result beyond a particular study. Prefer
        # the study's scope to a generic warning only on a unique match.
        # Preserve design questions and requests for independent replication.
        if (not methods and not any(k=='replication' for k,_ in limits)
                and not re.search(r'^(?:where|design|plan|how (?:can|should|do|could|would) (?:i|we|you)|help me) ',last)):
            studies=[j for j,conditions in enumerate(i.get('studyBounds',()))
                     if all(re.search('(?:^| )('+p+')',t) for p in conditions)]
            if len(studies)==1:
                row,reason=self.get('explore/senses/studies.json')['entries'][studies[0]]
                return [row],reason+' See the linked passage for the scope of the evidence.'
        if (not methods and not any(k in ('replication','universal') for k,_ in limits)
                and field_request(t) and i.get('fieldActors')
                and (re.search(r'\b(?:'+i['fieldActors']+r'|labor|labour|excluding|except for|not counting)\b',t))):
            gap=field_notice(t,dict(self.get('explore/senses/evidence-observation.json'),human=i['fieldActors']),bool(limits))
            if gap:return [],gap
        operational=roles and evidence_match(roles['operatorIndependence'],'.') and not evidence_match(roles['investigator'],'.')
        if operational and any(k=='replication' for k,_ in limits):
            limits=[(k,v) for k,v in limits if k!='replication']
            if not limits and evidence_match(roles['operation'],roles['claim']):limits=[('runtime',i['scope']['runtime'])]
        suggestion=evidence_prediction(scope,i.get('boundary'))
        if operational and suggestion=='replication':suggestion=None
        if roles and evidence_match(roles['priorQuestion'],'.'):suggestion=None
        if not limits and not methods and suggestion and suggestion!='reading' and purpose!='method':
            limits=[(suggestion,i['scope'].get(suggestion,'No independent replication is established by this search.'))]
        if limits:
            def priority(label):
                if label==observed:return -1
                return i['ordering'].index(label) if label=='replication' or evidence_match(i['prefer'][label],'.') else 10
            label,why=min(limits,key=lambda pair:priority(pair[0]))
            if label in ('participant','runtime','replication'):
                boundary=subject_boundary(t,last,roles)
                if boundary:return [],boundary
            # An outside observation can also look like a participant or runtime
            # question. Require an embedded outcome before changing its scope.
            if (label in ('participant','runtime') and roles and
                re.search(r'\b(?:whether|that|how often|how long)\b',last) and
                re.search(r'\b(?:'+roles['externalCheck']+r')\b',last)):
                repeat=self.get('explore/senses/evidence-replication.json')
                if measurement_plan(q,repeat.get('joint',{}).get('plan')):label='replication'
            evidence=self.get(f'explore/senses/evidence-{label}.json')
            plan=measurement_plan(q,evidence.get('joint',{}).get('plan'))
            if isinstance(why,int) and not plan:why=evidence['reasons'][why]
            # Require both the mechanism and the requested outcome for
            # conclusions that would otherwise apply to a neighboring task.
            # Prefer a quantity named in the follow-up over one in its
            # preamble. A short "how much was it?" still needs context.
            def outcome(clause):
                for pattern,text in evidence['outcomes']:
                    terms=pattern if isinstance(pattern,list) else [pattern]
                    if all(re.search('(?:^| )('+p+')',clause) for p in terms):return text
            frame=study_frame(q,evidence.get('joint',{}).get('frame'))
            joint=frame or plan or joint_evidence(scope,last,evidence.get('joint'))
            reason=joint
            if not reason and scope!=last and re.match(r'(how|what|which|did|was|were|where|has|have) ',last):
                reason=outcome(last)
            reason=reason or outcome(scope)
            focus=last if last!=scope and re.match(r'(how|what|which|did|was|were|where|has|have) ',last) else scope
            direct=purpose in ('participantStudy','runtimeTrace','generalClaim') and label!='replication'
            cohort=cohort_notice(last,evidence.get('design',{}).get('cohort'))
            units=operating_notice(scope,evidence.get('design'))
            # A single record must not displace a multi-measurement request.
            reason=units or joint or record or cohort or design_notice(last if direct else focus,evidence.get('design'),reason,direct)
            if not reason:
                details=[s for pattern,s in evidence['details'] if evidence_match(pattern,'.')]
                reason=' '.join([why]+details[:2])
            rows=[row for a,b,row in evidence['related'] if evidence_match(a,b)]
            if re.search('where do i try|can i practice|can i try',t):
                rows.insert(0,quick['notice-budget'])
            if not rows and (suggestion=='reading' or label in ('participant','runtime','universal')):
                mode='reading' if suggestion=='reading' else 'exercise'
                rows=worked_readings(self.rank(scope,d,[],scope,related_only=mode),scope,d)
            # A local example can have a useful explanation while
            # providing no evidence of an effect beyond its own scope.
            if (not rows and roles and not requested and not observed
                    and evidence_match(roles['exampleContext'],roles['exampleQuestion'])
                    and not evidence_match(roles['requestOutside'],'.')):
                leads=self.rank(t,d,[],q)
                passages={row[2]:row for row in leads if row[3] in ('Passage','Guide')}
                rows=worked_readings(list(passages.values())[:2],t,d)
            return rows,reason+(' Related reading only.' if rows else '')
        quotation=fold(q.strip('“”"'))
        if quotation.endswith('?') and len(quotation.split())>=5:
            table=self.get('explore/addresses/'+shard(quotation,2048)+'.json')['questions']
            if quotation in table:return table[quotation],'Question in the text. Read the surrounding passage.'
        if not methods:
            name=named_reading(q,d.get('namedReading'))
            if name:
                hits=address(name)
                table=self.get('explore/addresses/'+shard(name,2048)+'.json')
                more=table.get('readings',{}).get(name,[])
                if hits and (more or all(r[3] in ('Passage','Evidence passage','Source','Essay','Guide','Paper') for r in hits)):
                    return hits+[r for r in more if all(v[2]!=r[2] for v in hits)],'Named reading. Check the passage and its stated limits.'
        found=[(quick[k],why) for label,a,b,k,why in i['families'] if matches(a,b) and k in quick and not (nonmodel and label in ('architecture','model reference'))]
        found.extend((quick[k],why) for a,b,k,why in i['topics'] if matches(a,b))
        compact=t.replace(' ','')
        def family(r):
            names=(r[0],r[1],re.sub('-(pt|it|instruct|base)$','',r[1],flags=re.I))
            return (compact in ('gemma','qwen','deepseek','huginn','ouro') and words(r[1]).startswith(compact)
                or any(words(n).replace(' ','')==compact for n in names)
                or re.fullmatch(r'(qwen|gemma|deepseekv)\d+(\.\d+)?',compact) and words(r[1]).startswith(t+' '))
        models=[r for r in d['quick'] if r[3]=='Model' and family(r)]
        if models:return models,'Checkpoint family'
        literal=set(t.split())
        terms=literal.copy()
        for group in d['groups']:
            if terms.intersection(group.split()):terms.update(group.split())
        def pairs(rules,vocab,stem=lambda w:w):
            for k,left,right in rules:
                a,b=(vocab.intersection(map(stem,g.split())) for g in (left,right))
                if a and b and len(a|b)>1 and k in quick:yield k
        stem=lambda w:re.sub('(ing|ed|es|s)$','',w) if len(w)>5 else w
        base=list(pairs(d['symptoms'],literal)) or list(pairs(d['activities'],set(map(stem,literal)),stem))
        rules=list(pairs(d['rules'],terms))
        override=('notice-budget' in rules and 'first' in terms) or ('notice-skill' in rules and terms.intersection(('loss','loses','rival')))
        ids=rules+base if override else base+rules
        if not ids:
            for k,lesson in d['lessons'].items():
                vocab=lesson[0].split()
                if sum(w in literal for w in vocab)>=2 and sum(w in terms for w in vocab)>=3:ids.append(k)
        lead=[r for r,_ in found] or [quick[k] for k in dict.fromkeys(ids) if k in quick]
        if nonmodel:lead=[r for r in lead if r[0]!='parameter-history']
        basis={}
        neighbors={}
        results=self.rank(t,d,lead,q,basis=basis,neighbors=neighbors)
        # Repeated work and stored weights are different quantities. Keep
        # the explanation and put the parameter chart beside it.
        if (re.search(r'\b(loop|loops|repeated|recurrence|recurrent|shared|tied)\b',t)
                and re.search(r'\b(copies|stored|storage|weights|parameters)\b',t)
                and len(results)>2 and all(r[3]=='Passage' for r in results[:2])):
            chart=next((j for j,r in enumerate(results) if r[0]=='parameter-history'),0)
            if chart>1:results.insert(1,results.pop(chart))
        if methods:
            combined=methods+results
            return [r for j,r in enumerate(combined) if r[2] not in [p[2] for p in combined[:j]]],'Inspect the method and its limits. A procedure alone supplies no independent outcome.'
        offer=decision or competing_reading(sense_text,i,offer)
        if offer:
            choices,reason=clarify(offer)
            combined=results+choices
            return [r for j,r in enumerate(combined) if r[2] not in [p[2] for p in combined[:j]]],reason
        if results:
            selected=worked_readings(results,t,d)
            distinct=[r for j,r in enumerate(selected) if r[2] not in [p[2] for p in selected[:j]]]
            gap=passage_limit(last,distinct,basis,i.get('passageAsks',()),
                              lambda n:self.get(f'explore/senses/evidence-passages-{n}.json')['rules'])
            if gap:return distinct,gap
            reranked=neighbor_choice(distinct,d,neighbors)
            if reranked is not distinct and not passage_limit(last,reranked,basis,i.get('passageAsks',()),
                               lambda n:self.get(f'explore/senses/evidence-passages-{n}.json')['rules']):
                distinct=reranked
            return distinct,found[0][1] if found and results[0][2]==found[0][0][2] else 'Related passage · topic or text match'
        if not ids:
            terms={x for x in simple(q).split() if len(x)>3}-set('that this what when where which from have does with would about should could there then will their into show need they than your some more make were book'.split())
            if terms:
                hits=[(len(terms.intersection(row[6].split())),row[:6]) for row in self.get('explore/topics.json')['rows']]
                choices=[row for count,row in sorted(hits,key=lambda x:-x[0]) if count>=min(2,len(terms))][:5]
                if choices:return choices,'Shared terms in the chapter question or title'
        # Only offer a spelling after ordinary lookup failed. Never infer a
        # record identifier, rewrite a quotation or silently change a query.
        if not ids and token!=t and re.fullmatch('[a-z]{4,24}',token) and re.fullmatch(r'[a-zA-Z ]+[?]?',q):
            possible=set()
            for j in range(len(token)-1):
                candidate=token[:j]+token[j+1]+token[j]+token[j+2:]
                if candidate!=token and candidate in i['clarify']:
                    possible.add(candidate)
            if len(possible)==1:
                word=possible.pop()
                links,prompt=clarify(word)
                return links,'Did you mean “'+word+'”? '+prompt
        return [quick[k] for k in dict.fromkeys(ids)],'Practice or analysis' if ids else 'No matching record.'
    def open(self,row):
        k,_,url,kind=row[:4]
        if kind=='Passage' and len(row)>6:k=row[6]
        if kind in ('Passage','Activity'):url=url.removesuffix('--worked')
        if kind=='Passage' and '#' in k:
            file='agent/sections/'+k.replace('#','/')+'.json'
            obj=self.get(file)
            if not obj['url'].endswith(url):raise ValueError('Wrong anchor')
            return dict(citation=self.get('explore/citations/'+k.split('#')[0]+'.json')['records'][k.split('#')[1]] if PIN['library'] else None,heading=obj['heading'],excerpt=obj['text'][:2000],truncated=len(obj['text'])>2000,
                        tables=len(obj.get('tables',[])),continuation='/'+file)
        if kind in ('Study','Claim','Forecast'):
            reviewed=url.startswith('/products/evidence-registry/claim-citations.html#')
            table='reviews' if reviewed else 'claims' if kind=='Claim' else 'frontier'
            data=self.get('explore/'+table+'.json')
            for r in data['records']:
                if r['id']==re.sub('^(study|claim):','',k):return r
        if kind=='Source' and PIN['library']:
            for r in self.get('explore/sources/'+shard(k[7:])+'.json')['entries'].values():
                if 'source:'+r['id']==k:return r
        if kind=='Evidence passage' and k.startswith('reading:'):
            key='evidence_passage:'+k[8:]
            entry=self.get('explore/records/'+shard(key)+'.json')['entries'][key]
            node=entry['node']
            if node['id']!=key or '/'+node['url']!=url:raise ValueError('Wrong reading')
            return dict(entry,excerpt=node['summary'],continuation=url,limit=row[4])
        if kind=='Kit':
            return next(item for item in self.get('explore/downloads.json')['records']
                        if 'kit:'+item['anchor'][5:]==k)
        if kind=='Guide':return self.get('explore/guides/'+k[6:]+'.json')
        if kind=='Evidence passage' and k.startswith('registry:'):
            item=self.get('explore/records/'+shard(k)+'.json')['entries'][k]
            if item['id']!=k or item['continuation']!=url:raise ValueError('Wrong evidence section')
            return item
        if kind in ('Essay','Activity'):return {'open':url,'limit':row[4]}
        if ':' in k:
            return self.get('explore/records/'+shard(k)+'.json')['entries'].get(k,{'open':url})
        return {'open':url,'limit':'Consult the linked resource for the full record.'}
    def query(self,q,follow=False):
        start=(self.requests,self.bytes)
        rows,reason=self.search(q)
        matches=[]
        for k,title,url,kind,hint,*op in rows:
            if kind=='Passage' and len(op)>1:k=op[1]
            matches.append(dict(id=k,title=title,url=url,kind=kind,edition=PIN['book'],scope=hint,
                evidence='Reading lead. Check underlying support.',provenance='Edition directory',
                follow=dict(name=op[0] if op else 'passage',arguments=dict(id=k,revision=PIN['book']))))
            if kind in ('Passage','Activity') and url.endswith('--worked'):
                matches[-1]['section_url']=url.removesuffix('--worked')
            if kind in ('Passage','Essay') and len(op)>2:
                matches[-1]['disclosures']=[dict(title=label,url=url.partition('#')[0]+'#'+target)
                                             for label,target in op[2]]
        result=dict(revision=PIN['book'],reason=reason,matches=matches)
        result['total']=len(rows)
        if follow:
            if len(rows)!=1:raise ValueError('Use a single precise ID from the directory')
            result['record']=self.open(rows[0])
        result['trace']=dict(requests=self.requests-start[0],bytes=self.bytes-start[1])
        return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('queries',nargs='+')
    parser.add_argument('--open',action='store_true')
    args=parser.parse_args()
    try:
        client=Reader(args.base)
        print(json.dumps(dict(queries=[client.query(q,args.open) for q in args.queries]),ensure_ascii=False))
    except (OSError,ValueError) as e:
        sys.exit('Transport failure' if isinstance(e,OSError) else str(e))
