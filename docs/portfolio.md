# What changes a research decision?

In the saved Nürnberg example, **Lichtbogen Demo NUE09** starts at 75 points. The company, contact and sources are fictional. The example URLs use a reserved domain and are intentionally unreachable.

| Evidence | Points |
|---|---:|
| Named executive | +10 |
| Office address | +10 |
| Target sector | +10 |
| Site size of at least 50 people | +20 |
| Employee benefit | +15 |
| Meal subsidy | +10 |
| **Initial score** | **75** |

In **Test new evidence**, select the company, enter `https://example.invalid/canteen` and add `Kantine`. Recalculate. The score drops to **45** and the account moves to **Review**. A person should check whether the canteen serves the same building and covers busy days. Running the market again clears the temporary evidence.

## Offline validation

Run `py -m unittest discover -s tests -v` from the repository root. The five tests check the saved fixture, market counts and blocked drafts, temporary evidence and reset, booking and opt-out behavior, and the presence of ten nonempty files per creative format. File checks do not assess design quality or video playback.

## Suggested pilot

Give two reviewers the same fictional records in different orders. Have one start with the ranked view and one with the unsorted list. Swap approaches on a second matched set. Ask each person to identify ten accounts for further research and state the missing evidence.

Compare median time per reviewed account, agreement on the next action and the proportion of selections with an unresolved canteen risk. Review disagreements before changing the scoring weights. These are proposed measurements.
