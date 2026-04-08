#!/usr/bin/env nextflow
nextflow.enable.dsl=2

/*
 * PepClassFlow — A Modular Nextflow Workflow for
 * Reproducible Bioactive Peptide Classification
 * Version: 1.0.0
 */

log.info """
╔═══════════════════════════════════════════════╗
║           P e p C l a s s F l o w            ║
║   Reproducible Bioactive Peptide Classifier   ║
║                  v1.0.0                       ║
╚═══════════════════════════════════════════════╝
  Positive FASTA : ${params.positive_fasta}
  Output dir     : ${params.outdir}
  CV Folds       : ${params.cv_folds}
  Random Seed    : ${params.random_seed}
"""

process PREPROCESS {
    tag "preprocessing"
    publishDir "${params.outdir}/01_preprocessing", mode: 'copy'

    input:
    path positive_fasta

    output:
    path "clean_positive.fasta", emit: clean_fasta
    path "preprocessing_stats.txt", emit: stats

    script:
    """
    python3 ${projectDir}/bin/01_preprocess.py \
        --input  ${positive_fasta} \
        --output clean_positive.fasta \
        --stats  preprocessing_stats.txt
    """
}

process FETCH_SWISSPROT {
    tag "swissprot"
    publishDir "${params.outdir}/02_swissprot", mode: 'copy'

    output:
    path "uniprot_sprot.fasta", emit: swissprot_fasta

    script:
    """
    python3 ${projectDir}/bin/02_fetch_swissprot.py \
        --local  ${params.swissprot_local} \
        --url    ${params.swissprot_url} \
        --output uniprot_sprot.fasta
    """
}

process GENERATE_NEGATIVE {
    tag "negative_generation"
    publishDir "${params.outdir}/03_negative", mode: 'copy'

    input:
    path clean_positive
    path swissprot

    output:
    path "clean_negative.fasta", emit: negative_fasta
    path "negative_stats.txt",   emit: stats

    script:
    """
    python3 ${projectDir}/bin/03_generate_negative.py \
        --positive   ${clean_positive} \
        --swissprot  ${swissprot} \
        --output     clean_negative.fasta \
        --stats      negative_stats.txt \
        --threshold  ${params.similarity_threshold} \
        --seed       ${params.random_seed}
    """
}

process EXTRACT_FEATURES {
    tag "feature_extraction"
    publishDir "${params.outdir}/04_features", mode: 'copy'

    input:
    path clean_positive
    path clean_negative

    output:
    path "features_positive.csv", emit: pos_features
    path "features_negative.csv", emit: neg_features

    script:
    """
    python3 ${projectDir}/bin/04_extract_features.py \
        --positive ${clean_positive} \
        --negative ${clean_negative} \
        --out_pos  features_positive.csv \
        --out_neg  features_negative.csv
    """
}

process CONSTRUCT_DATASET {
    tag "dataset_construction"
    publishDir "${params.outdir}/05_dataset", mode: 'copy'

    input:
    path pos_features
    path neg_features

    output:
    path "train.csv",         emit: train
    path "test.csv",          emit: test
    path "val.csv",           emit: val
    path "dataset_stats.txt", emit: stats

    script:
    """
    python3 ${projectDir}/bin/05_construct_dataset.py \
        --positive  ${pos_features} \
        --negative  ${neg_features} \
        --test_size ${params.test_size} \
        --val_size  ${params.val_size} \
        --seed      ${params.random_seed} \
        --stats     dataset_stats.txt
    """
}

process TRAIN_EVALUATE {
    tag "training_evaluation"
    publishDir "${params.outdir}/06_models", mode: 'copy'

    input:
    path train
    path test
    path val

    output:
    path "metrics_summary.csv",    emit: metrics
    path "roc_curves.png",         emit: roc_plot
    path "best_model.pkl",         emit: best_model
    path "best_model_name.txt",    emit: best_model_name
    path "cv_results.csv",         emit: cv_results
    path "confusion_matrices.png", emit: conf_matrix

    script:
    """
    python3 ${projectDir}/bin/06_train_evaluate.py \
        --train    ${train} \
        --test     ${test} \
        --val      ${val} \
        --cv_folds ${params.cv_folds} \
        --seed     ${params.random_seed}
    """
}

process EXPLAIN {
    tag "explainability"
    publishDir "${params.outdir}/07_explainability", mode: 'copy'

    input:
    path best_model
    path best_model_name
    path test

    output:
    path "shap_summary.png",       emit: shap_plot
    path "feature_importance.png", emit: feat_imp_plot
    path "top_features.csv",       emit: top_features

    script:
    """
    python3 ${projectDir}/bin/07_explain.py \
        --model      ${best_model} \
        --model_name ${best_model_name} \
        --test       ${test}
    """
}

process GENERATE_REPORT {
    tag "report"
    publishDir "${params.outdir}/report", mode: 'copy'

    input:
    path preprocessing_stats
    path negative_stats
    path dataset_stats
    path metrics
    path cv_results
    path roc_plot
    path conf_matrix
    path shap_plot
    path feat_imp_plot
    path top_features
    path best_model_name

    output:
    path "PepClassFlow_Report.md",  emit: markdown
    path "PepClassFlow_Report.pdf", emit: pdf

    script:
    """
    python3 ${projectDir}/bin/08_generate_report.py \
        --preprocessing_stats ${preprocessing_stats} \
        --negative_stats      ${negative_stats} \
        --dataset_stats       ${dataset_stats} \
        --metrics             ${metrics} \
        --cv_results          ${cv_results} \
        --roc_plot            ${roc_plot} \
        --conf_matrix         ${conf_matrix} \
        --shap_plot           ${shap_plot} \
        --feat_imp_plot       ${feat_imp_plot} \
        --top_features        ${top_features} \
        --best_model_name     ${best_model_name} \
        --title               "${params.report_title}"

    pandoc PepClassFlow_Report.md \
        -o PepClassFlow_Report.pdf \
        --pdf-engine=xelatex \
        -V geometry:margin=1in \
        -V fontsize=11pt \
        --toc
    """
}

workflow {
    fasta_ch     = Channel.fromPath(params.positive_fasta, checkIfExists: true)
    preprocessed = PREPROCESS(fasta_ch)
    swissprot    = FETCH_SWISSPROT()
    negatives    = GENERATE_NEGATIVE(preprocessed.clean_fasta, swissprot.swissprot_fasta)
    features     = EXTRACT_FEATURES(preprocessed.clean_fasta, negatives.negative_fasta)
    dataset      = CONSTRUCT_DATASET(features.pos_features, features.neg_features)
    trained      = TRAIN_EVALUATE(dataset.train, dataset.test, dataset.val)
    explained    = EXPLAIN(trained.best_model, trained.best_model_name, dataset.test)

    GENERATE_REPORT(
        preprocessed.stats,
        negatives.stats,
        dataset.stats,
        trained.metrics,
        trained.cv_results,
        trained.roc_plot,
        trained.conf_matrix,
        explained.shap_plot,
        explained.feat_imp_plot,
        explained.top_features,
        trained.best_model_name
    )
}
