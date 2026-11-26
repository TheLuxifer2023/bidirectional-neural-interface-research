# Joint availability bounds

Let F denote an independently defined feasible case, A availability of current authorization, and B availability of an effect observation. With q = P(F) > 0, a = P(A), and b = P(B), sharp bounds for P(A and B given F) are max(0, q+a+b−2)/q and min(q,a,b)/q. With rates measured within F, the usual two-event bounds apply directly.

The worked case uses q = 364651875/1073741824, a = 15/16, and b = 7/8. Unconditional marginals give a lower bound of 44.79%. The same marginals measured inside F give 81.25%. The script constructs attaining probability tables and independently checks 648 discrete parameter combinations. Rates are synthetic model parameters.

Run from the repository root.

```text
python SELECTED_EXPERIMENTS/availability_bounds/run.py
```
