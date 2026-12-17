# AI100 HW8 — lab files

- [Student Score Lab](student_score_lab/)
- [Fraud Tree Lab](fraud_tree_lab/)

## Execution status

All four notebooks contain saved outputs: 98 executed code cells, no recorded execution errors, and 20 charts. The datasets, trained regression models, and student score scoreboard are included. The [notebook execution workflow](https://github.com/moayadfitaihim/ai-hw8/actions/runs/49652704937) and [plot rendering workflow](https://github.com/moayadfitaihim/ai-hw8/actions/runs/49653268641) both completed successfully.

## Reproduction

The preprocessing notebook includes all nine instructor-provided patches. Run the student score notebooks 01, 02, and 03 in order. The fraud notebook compares entropy and Gini on the same synthetic dataset. To reproduce the lab runs from a local clone, install the dependencies and use the helper:

```bash
python3 -m pip install -r student_score_lab/requirements.txt -r fraud_tree_lab/requirements.txt nbformat nbclient ipykernel
python3 prepare_hw8.py --source . --out ../HW8_ready
```

The helper prompts for predictions, executes the notebooks on synthetic data, and generates discussion drafts from measured results.

## Outstanding review

The instructor lab code was recovered from the [public reference repository](https://github.com/Shaurya-cloud-crypto/ai100-hw8); prior student answers, guesses, and outputs were removed before execution. Use the instructor's original ZIPs if available. The available fraud notebook contains only four of the five checkpoint calls described in the course README; obtain the official missing Q2 before submission. Notebook predictions and discussion drafts are AI-assisted suggestions, not personally recorded student responses. Review checkpoint answers, write or revise personal reflections, and check all rubric and disclosure requirements before submitting.
