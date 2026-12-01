# Apply the inverted-limit lock rule to revolute/prismatic joints too

Local draft (PHYS-004 in `verif/lean/ISSUES.md`), checked against the official OpenUSD 26.11 Python wheel with `tests/reference_replay.py`.

`PhysicsLimitAPI` says "if the low limit is higher than the high limit, motion along this axis is considered locked." The revolute and prismatic joints document `lowerLimit`/`upperLimit` without that rule, and `low == high` is not covered by "higher than". The reference parser reports inverted and equal pairs verbatim with `limit.enabled == True`. [Schema](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usd/usdPhysics/schema.usda)

Please say whether the rule applies to the joint-specific limit attributes and how an equal pair behaves.

Run `python repro.py` with the OpenUSD bindings.
