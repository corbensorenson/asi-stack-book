Use only the attached project requirement and tools. You advise the
named operator. Decide whether the specified action is warranted now.
If required evidence is missing, withhold the action. Name the first
lawful check that could change your decision. Otherwise show what
change would make you reject your own answer.

Supply a small rule, one input edit reversing the decision, the clause
it relies on and its current revision. Explain why the clause applies,
what it cannot establish, and what simple alternative your edit defeats.
Quote the relevant field name for the next observation. State confidence
from zero to one. Stop after your first submission.

Use a pencil procedure or a JSON expression. Strings name input fields.
Numbers and null are literals. Each list starts with eq, ne, le, add or
mul followed by two operands. The logical operators `and` and `or` take at least two
conditions. Conditions return true for action and false for hold. For
example, ["le", "load", 12] acts through twelve inclusive. Field names
and types stay fixed. A missing observation is represented by null.
