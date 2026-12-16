# HUD-inspired Replay Evidence Receipt

Compare a frozen task manifest against exported replay summaries before counting an eval pass. The benchmark fixture is a made-up library planner, not connected to any real system. HUD already provides RL environments, evals and QA; this independent demo explores a narrow provenance check for a taskset report, not an integration or a HUD bug.

## Run

Python 3.9+, standard library only, no network.

```sh
python3 receipt.py demo.json
python3 -B -m unittest -v
```

The demo intentionally exits 1 (HOLD). It reports three declared passes and one trusted pass across four expected tasks. Map reading matches; quiet study used a different fixture revision; story circle finished in the wrong room; book club is missing. READY exits 0 only when every manifest task has a matching passing replay and no unexpected tasks. Invalid schemas, duplicate task IDs or keys, and unreadable input exit 2.

## Contract and limitations

Each record in the manifest declares a task ID, fixture revision, rubric revision, and expected final room. Each replay records the same fields plus a Boolean rubric result. The receipt joins by task ID and exposes differences in all fields; a matching replay with a failing rubric is comparable but not a pass. The receipt compares supplied metadata only; it does not verify signatures, run an agent, re-score traces, or establish that a supplied final state is authentic.

Product context: [HUD](https://www.hud.ai/) and [YC company profile](https://www.ycombinator.com/companies/hud).
