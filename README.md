# AI100 HW8 — working lab files

- [Student score lab](student_score_lab/)
- [Fraud tree lab](fraud_tree_lab/)

**Status: not ready to submit.** The preprocessing notebook now includes all nine instructor-provided code patches; the notebooks are not yet executed. The instructor lab code was recovered from the [public reference repository](https://github.com/Shaurya-cloud-crypto/ai100-hw8); the prior student's answers, guesses and outputs were removed. Use the instructor's original ZIPs if available. The reference fraud notebook has only four of the five checkpoint calls described in the course README.

Download this repository as a ZIP or clone it locally. Install requirements in each lab. Use the helper below to reproduce the baseline and each incremental patch run, or run the notebooks manually. Run notebooks 02 and 03 in order. Run the fraud notebook with entropy and then Gini, recording both sets of metrics. The data generators create the synthetic CSVs. Answer checkpoints and discussion in the notebooks, save with all outputs visible, and upload the resulting notebooks, generated data, and scoreboard. Verify all rubric requirements before submitting.

## Lab execution helper

From a local clone of this repository, install the dependencies and run:

```bash
python3 -m pip install -r student_score_lab/requirements.txt -r fraud_tree_lab/requirements.txt nbformat nbclient ipykernel
python3 prepare_hw8.py --source . --out ../HW8_ready
```

The helper prompts for your predictions, executes the notebooks on synthetic data, and generates discussion drafts from the measured results. Review all checkpoint results and discussion drafts before committing the executed files. The helper has not been tested in this repository's runtime yet; the missing fraud Q2 must be recovered from the official lab.

Automated execution completed. Notebook predictions and discussion drafts are AI-assisted suggestions, not personally recorded student responses. Review all results and obtain the official missing fraud checkpoint before submitting.
