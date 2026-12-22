"""Separate reading suggestions from incident facts and explicit scope."""
from pathlib import Path
import runpy
import sys


def check(site):
    m=runpy.run_path(str(site/'explore/lookup.py'))
    client=m['Reader'](str(site))
    rules=client.get('explore/seek.json')['intents']['referral']
    def focus(q):
        return m['reading_request'](q,rules)

    for intro in [
        'Someone recommended the chapter on optimization.',
        'My colleague suggested starting with the verification chapter.',
        'I was referred to the inference guide.',
        'Our instructor suggested reading the memory section.',
        'We were told to look in the chapter on planning.',
    ]:
        for request in [
            'Why does the grant expire before the queued action runs?',
            'Which of two conflicting records should the system believe?',
            'Did a different lab replicate the training result?',
            'What if we change the agent memory again?',
        ]:
            query=intro+' '+request
            assert focus(query)==request,query
            assert client.search(query)==client.search(request),query

    for query in [
        'The payment failed after the bank took the money. Should I press the button again?',
        'A vendor recommended the book. Can I replay that build?',
        'We were referred to the memory section. What does it recommend?',
        'They suggested the architecture chapter. Where is the exercise in that chapter?',
        'They suggested reading the training chapter. Is its proposed experiment affordable?',
        'I only want the results from the training chapter. Which method won?',
        'I was told to read Chapter 17. How do I find the relevant study?',
        'Our instructor suggested reading the memory section. Which part?',
        'Someone suggested the training chapter. Did the authors measure retention?',
        'I was told to ignore the experimental study. What was the outcome of the trial?',
        'I was told to read the guide before running the study. Can I skip the first step?',
        'Someone suggested reading the chapter on proof and authority. Is there a paper?',
    ]:
        assert focus(query)==query,query
    print('20 comparable referrals and 12 retained facts, references or constraints passed')


if __name__=='__main__':
    check(Path(sys.argv[1]))
