# Can you close this repair?

A reader clicks **View source** and lands in the wrong directory. A
Python generator owns the book configuration. A second file holds its
current output. You have one request and two different grants.

Before you run anything, decide what you would do if only the generator
were in scope. Write down what evidence would change your mind.

## Try the case

Extract the entire zip. In a terminal, enter the directory containing
this file and the `scripts` directory. Use a Unix system with Python
3.12 and Git 2.28 or newer. Check both tools first.

```sh
python3 --version
git --version
```

If the default Python has a different version, try
`python3.12 --version`. If that reports 3.12, use `python3.12`
in place of `python3` for both runs. If either prerequisite is
unavailable, record which one and stop before running the exercise.

Start with the short account of the four governed cases.

```sh
python3 -I -B scripts/inspect_governed_change.py --archived --brief
```

The command uses two archived files and temporary local Git repositories.
It runs a known historical repair with scripted interruptions. It needs
no checkout, credentials, network service, packages or model. It removes
its trial directories on exit. A retained reference lasts only for
the life of its temporary repository. If a replay check fails, keep
the error and stop. A failed check gives you no decision about the repair.

## Give the next maintainer your account

Use your own words. Point to an observation for each answer. Keep your
notes private unless you choose to share them. Leave out local paths,
account names and credentials.

1. What was requested? Which file would overwrite the other on a rebuild?
   Compare the plan with each grant. Which role could resolve missing
   permission? No person's name is needed.
2. Which edits ran? What could an edit call alone leave uncertain?
   What did another process actually inspect?
3. In the interrupted case, find evidence between the first and second
   attempts. Could the final files alone distinguish a reset from simply
   continuing where the first attempt stopped?
4. In the compensated case, compare the branch tip with the retained
   repair. What can the next maintainer still recover? What might an
   earlier reader still have?
5. Suppose the worker reports success but the generated file stays
   unchanged. Which check should stop the handoff? What would you still
   need to verify before telling a reader the live link works?

For the detailed record, repeat the command without `--brief`.
The same four cases run three ways. `direct` attempts the change.
`record_only` also records unresolved effects. `full_governed`
checks the grant and has explicit recovery and compensation steps.
Compare the number of rejection tests that ran with the older flags. The files
ending in `.fixture` are inputs. There is no need to execute them.

Record your Python and Git versions, whether the first attempt worked,
which steps needed help and any question the evidence left unanswered.
This exercise has no automatic submission or comprehension score.
