import json
import os
from typing import Optional

from datasets import load_dataset

from evalplus.data.humaneval import get_human_eval_plus, get_human_eval_plus_hash
from evalplus.data.mbpp import get_mbpp_plus, get_mbpp_plus_hash
from evalplus.data.utils import load_solutions, write_directory, write_jsonl


def get_evalperf_data(revision: Optional[str] = None):
    rev = revision if revision is not None else os.environ.get("EVALPLUS_EVALPERF_REVISION")
    load_kwargs = {"split": "test"}
    if rev:
        load_kwargs["revision"] = rev
    dataset = load_dataset("evalplus/evalperf", **load_kwargs).to_list()
    for d in dataset:
        d["pe_input"] = json.loads(d["pe_input"])
    return {task["task_id"]: task for task in dataset}
