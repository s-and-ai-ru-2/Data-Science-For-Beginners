# The Data Science Lifecycle: Analyzing

|![ Sketchnote by [(@sketchthedocs)](https://sketchthedocs.dev) ](../../sketchnotes/15-Analyzing.png)|
|:---:|
| Data Science Lifecycle: Analyzing - _Sketchnote by [@nitya](https://twitter.com/nitya)_ |

## [Pre-Lecture Quiz](https://ff-quizzes.netlify.app/en/ds/quiz/28)

Analyzing in the data lifecycle confirms that the data can answer the questions that are proposed or solving a particular problem. This step can also focus on confirming a model is correctly addressing these questions and problems. This lesson is focused on Exploratory Data Analysis or EDA, which are techniques for defining features and relationships within the data and can be used to prepare the data for modeling. 

 We'll be using an example dataset from [Kaggle](https://www.kaggle.com/balaka18/email-spam-classification-dataset-csv/version/1) to show how this can be applied with Python and the Pandas library. This dataset contains a count of some common words found in emails, the sources of these emails are anonymous. Use the [notebook](notebook.ipynb) in this directory to follow along.

## Exploratory Data Analysis

The capture phase of the lifecycle is where the data is acquired as well as the problems and questions at hand, but how do we know the data can help support the end result? 
Recall that a data scientist may ask the following questions when they acquire the data:
-   Do I have enough data to solve this problem?
-   Is the data of acceptable quality for this problem?
-   If I discover additional information through this data, should we consider changing or redefining the goals?
Exploratory Data Analysis is the process of getting to know that data and can be used to answer these questions, as well identify the challenges of working with the dataset. Let’s focus on some of the techniques used to achieve this.

## Data Profiling, Descriptive Statistics, and Pandas
How do we evaluate if we have enough data to solve this problem? Data profiling can summarize and gather some general overall information about our dataset through techniques of descriptive statistics. Data profiling helps us understand what is available to us, and descriptive statistics helps us understand how many things are available to us. 

In a few of the previous lessons, we have used Pandas to provide some descriptive statistics with the [`describe()` function]( https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.describe.html). It provides the count, max and min values, mean, standard deviation and quantiles on the numerical data. Using descriptive statistics like the `describe()` function can help you assess how much you have and if you need more.

## Sampling and Querying
Exploring everything in a large dataset can be very time consuming and a task that’s usually left up to a computer to do. However, sampling is a helpful tool in understanding the data and allows us to have a better understanding of what’s in the dataset and what it represents. With a sample, you can apply probability and statistics to come to some general conclusions about your data. While there’s no defined rule on how much data you should sample it’s important to note that the more data you sample, the more precise of a generalization you can make of about data. 
Pandas has the [`sample()` function in its library](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.sample.html) where you can pass an argument of how many random samples you’d like to receive and use. 

General querying of the data can help you answer some general questions and theories you may have. In contrast to sampling, queries allow you to have control and focus on specific parts of the data you have questions about. 
The [`query()` function](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.query.html) in the Pandas library allows you to select columns and receive simple answers about the data through the rows retrieved.

## Exploring with Visualizations
You don’t have to wait until the data is thoroughly cleaned and analyzed to start creating visualizations. In fact, having a visual representation while exploring can help identify patterns, relationships, and problems in the data. Furthermore, visualizations provide a means of communication with those who are not involved with managing the data and can be an opportunity to share and clarify additional questions that were not addressed in the capture stage. Refer to the [section on Visualizations](/3-Data-Visualization) to learn more about some popular ways to explore visually.

## Exploring to identify inconsistencies
All the topics in this lesson can help identify missing or inconsistent values, but Pandas provides functions to check for some of these. [isna() or isnull()](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.isna.html) can check for missing values. One important piece of exploring for these values within your data is to explore why they ended up that way in the first place. This can help you decide on what [actions to take to resolve them](/2-Working-With-Data/08-data-preparation/notebook.ipynb).

## [Post-lecture quiz](https://ff-quizzes.netlify.app/en/ds/quiz/29)

## Assignment

[Exploring for answers](assignment.md)

## Applied Lab: Client-Side Sampling Consent State Machine (Mock / Local Simulation)

In the `Sampling and Querying` step of the data science lifecycle, accessing a sample for analysis requires clear data ownership and explicit client consent. This local lab models a server request for client-side model sampling as a three-state local state machine (`pending`, `approved`, `denied`) and compares the stateful implementation (`ClientSamplingRequest`) against an explicit expected-result table and stateless independent reference (`EXPECTED_OUTCOME_TABLE` / `independent_reference_eval`) on identical inputs.

- **Implementation:** [applied-labs/r39-t043/example.py](applied-labs/r39-t043/example.py)
- **Tests:** [applied-labs/r39-t043/test_consent_state_machine.py](applied-labs/r39-t043/test_consent_state_machine.py)
- **Prerequisite tools:** Python 3 (`python3`, standard library only; no model download, paid provider, GPU, or physical device required)
- **Simulation / mock boundary:** Model sampling is simulated by the deterministic local callable `local_model_stub`. Unlike production client-server sampling or Pandas EDA over the Kaggle email-spam CSV, this example does **not** perform real network/TLS transport, cryptographic consent signing, concurrent locking, or real trained-model inference.

### Exact Invocation

Run from the repository root:

```bash
python3 4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t043/example.py
```

Run the test suite:

```bash
python3 -m unittest discover -s 4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t043 -p "test_*.py"
```

### Fixture and Expected Output

- **Fixture (`DEFAULT_SCENARIOS`, `sample_size=2`):**
  1. `approved-once` (`["approve"]`) -> `final_state="approved"`, `model_calls=1`, `duplicate_rejected=false`, `has_sample=true`
  2. `denied-once` (`["deny"]`) -> `final_state="denied"`, `model_calls=0`, `duplicate_rejected=false`, `has_sample=false`
  3. `duplicate-approve-rejected` (`["approve", "approve"]`) -> `final_state="approved"`, `model_calls=1`, `duplicate_rejected=true`, `has_sample=true`
  4. `approve-after-deny-rejected` (`["deny", "approve"]`) -> `final_state="denied"`, `model_calls=0`, `duplicate_rejected=true`, `has_sample=false`
  5. `pending-no-decision` (`[]`) -> `final_state="pending"`, `model_calls=0`, `duplicate_rejected=false`, `has_sample=false`
- **Expected comparison output:**
  - `all_match`: `true`, `mismatches`: `[]`, `total_scenarios`: `5`
  - `mode`: `"deterministic_local_state_machine_mock (mock model_stub, no network/real model)"`

