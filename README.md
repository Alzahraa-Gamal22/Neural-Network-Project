# Banking Customer Intent Detection

## Project Overview

Banking Customer Intent Detection is an Natural Language Processing (NLP) project focused on understanding customers' banking-related inquiries and identifying the intent behind each message.

Customers interact with banks through different channels to ask questions, report issues, and request services. These inquiries may be written in different ways, even when customers have the same goal.

The project aims to analyze these text-based inquiries and organize them into meaningful intent categories, helping make customer support more efficient and improving the overall banking service experience.

## Problem Statement

Banking institutions receive a large number of customer inquiries covering different services and problems, such as:

- Checking account balances.
- Reporting cash withdrawal issues.
- Asking about card activation.
- Following up on bank transfers.
- Reporting problems with cash deposits.
- Asking about payments and transactions.

Understanding the actual purpose of each inquiry is essential for directing customers to the appropriate service.

Manually reviewing and categorizing these messages can be time-consuming and difficult to manage at scale.

This project addresses the challenge of identifying customer intentions from natural language text and organizing inquiries into predefined banking-related categories.

## Project Objectives

- Understand the structure and characteristics of banking customer inquiries.
- Explore and analyze the dataset to identify patterns and data quality issues.
- Prepare raw text data for NLP processing.
- Clean and normalize customer messages while preserving meaningful information.
- Organize customer inquiries into their corresponding intent categories.
- Establish a consistent and reusable data preprocessing pipeline.
- Prepare structured datasets that can be used in further NLP experiments.

## Dataset

The project uses the **BANKING77** dataset, which contains real-world-style banking customer service queries.

**Dataset Overview:**

| Attribute | Description |
|---|---|
| Dataset Name | BANKING77 |
| Total Records | 13,083 |
| Training Records | 10,003 |
| Testing Records | 3,080 |
| Number of Intent Categories | 77 |
| Input Feature | Customer inquiry text |
| Target Feature | Intent category |

Each record contains a customer inquiry and its corresponding intent category.

The dataset covers a wide range of banking services, transactions, account-related questions, card issues, and payment problems.

## Data Understanding and Exploration

The initial data exploration process focuses on understanding the dataset before applying any transformations.

The following activities are performed:

- Inspecting dataset dimensions and column names.
- Checking data types and overall dataset information.
- Identifying missing values.
- Detecting duplicate records.
- Examining the number and distribution of intent categories.
- Reviewing sample customer inquiries.
- Analyzing text length and word count distributions.
- Identifying variations in customer writing patterns.

These steps help identify potential data quality issues and understand the nature of the text before preprocessing.

## Text Preprocessing and Cleaning

Text preprocessing is an important stage because customer inquiries may contain inconsistent capitalization and unnecessary whitespace.

The cleaning process includes:

1. **Lowercasing:** Converting all text to lowercase to maintain consistency.
2. **Whitespace Normalization:** Removing leading and trailing spaces and replacing multiple consecutive spaces with a single space.
3. **Preserving Punctuation:** Keeping punctuation marks because they may contribute to the meaning of customer inquiries.
4. **Preserving Numbers and Symbols:** Retaining important banking-related information such as transaction amounts and account references.
5. **Preserving Negation:** Keeping words such as "not" and contractions such as "didn't", since removing them may change the meaning of a message.

The objective is to standardize the text without removing information that may be important for understanding customer intent.

## Data Preparation

After cleaning, the data is prepared for consistent processing.

The preparation steps include:

- **Train-Validation Split:** Splitting the original training data into training and validation subsets using an 80/20 ratio.
- **Stratified Sampling:** Maintaining the distribution of intent categories across the training and validation subsets.
- **Tokenization:** Converting text into sequences of numerical tokens.
- **Padding and Truncation:** Standardizing sequence lengths to ensure consistent input dimensions.
- **Label Encoding:** Converting the 77 intent categories into numerical labels while maintaining their mapping to the original category names.

The test dataset is kept separate from the training and validation data to preserve its role as an independent evaluation dataset.

## Project Structure

```text
Banking-Customer-Intent-Detection/
│
├── data/
│   ├── raw/
│   │   ├── train.csv
│   │   └── test.csv
│   │
│   └── processed/
│       └── banking77_processed.npz
│
├── models/
│   └── preprocessing/
│       ├── tokenizer.pkl
│       ├── label_encoder.pkl
│       └── config.pkl
│
├── notebooks/
│
├── README.md
└── .gitignore
```

## Expected Outcome

The project aims to provide a clean, structured, and reusable dataset that represents banking customer inquiries and their corresponding intentions.

By organizing customer messages into meaningful categories, the project supports the development of more efficient customer service workflows, better inquiry routing, and improved understanding of customer needs.

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- TensorFlow / Keras

## Dataset Reference

BANKING77: A Dataset for Intent Detection in Banking Domain.

The dataset was introduced in the research paper:

*https://huggingface.co/papers/2003.04807* 

**Live Demo:**
[Neural Network Project](https://neural-network-project-jth6aekmag87sojxetwkna.streamlit.app/)

Explore the deployed application and test the trained BiLSTM model for Banking77 customer intent classification.

