"""
Type 4 -- Parallel (Fan-out / Fan-in) Agent

Independent sub-tasks run at the same time instead of sequentially, then
their results are merged. Good for cutting latency when sub-tasks are
genuinely independent (fact-checking a draft AND checking its tone).

This script proves the parallelism is real by timestamping both calls --
if they're truly concurrent, both timestamps land within milliseconds of
each other, not offset by however long one call takes.

Run:
    python type4_parallel_agent.py
"""

import datetime
from concurrent.futures import ThreadPoolExecutor
from _shared import call_model

DRAFT = "The Eiffel Tower was built in 1887 and is located in Berlin, Germany."


def fact_check(draft):
    start = datetime.datetime.now()
    result = call_model(
        [{"role": "user", "content": f"Fact-check this claim in one short sentence:\n{draft}"}]
    ).content
    end = datetime.datetime.now()
    return result, start, end


def tone_check(draft):
    start = datetime.datetime.now()
    result = call_model(
        [{"role": "user", "content": f"Is this clear and appropriately concise? Answer in one sentence:\n{draft}"}]
    ).content
    end = datetime.datetime.now()
    return result, start, end


def main():
    print(f"Draft: {DRAFT}\n")
    print("Running fact-check and tone-check concurrently...\n")

    with ThreadPoolExecutor(max_workers=2) as pool:
        fact_future = pool.submit(fact_check, DRAFT)
        tone_future = pool.submit(tone_check, DRAFT)
        fact_result, fact_start, fact_end = fact_future.result()
        tone_result, tone_start, tone_end = tone_future.result()

    print(f"Fact-check started {fact_start.time()}, finished {fact_end.time()}")
    print(f"  -> {fact_result}\n")
    print(f"Tone-check started {tone_start.time()}, finished {tone_end.time()}")
    print(f"  -> {tone_result}\n")

    overlap = fact_start < tone_end and tone_start < fact_end
    print(f"Timestamps overlap (proof of real concurrency): {overlap}")


if __name__ == "__main__":
    main()
