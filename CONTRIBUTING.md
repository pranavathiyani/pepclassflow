# Contributing to PepClassFlow

Thank you for your interest in contributing to PepClassFlow.

## How to Contribute

### Reporting Bugs
Open an issue with the label `bug`. Include your OS, conda environment details,
Nextflow version, and the full error message.

### Suggesting Features
Open an issue with the label `enhancement`. Describe the use case clearly.

### Submitting Pull Requests

1. Fork the repository
2. Create a feature branch
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. Make your changes following the code style below
4. Test your changes end-to-end with a sample FASTA
5. Submit a pull request with a clear description

## Code Style

- Python scripts follow PEP8
- All scripts include a module docstring
- Argument parsing via `argparse`
- Print statements use `[PROCESS_NAME]` prefix for log clarity
- No hardcoded paths — all paths passed via arguments

## Extending the Pipeline

To add a new classifier to Step 6, add it to the `build_models()` function
in `bin/06_train_evaluate.py`. The pipeline handles everything downstream
automatically.

To add a new feature descriptor, extend `bin/04_extract_features.py` with
the new Pfeature command and include the output in the concatenation step.

## Contact

For questions, open a GitHub issue or email:
pranavathiyani@scbt.sastra.edu
