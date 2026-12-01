# UNIDATA GUARDIAN

## System Architecture and Workflow Documentation

**Project Title:** UniData Guardian – University Academic Data Quality and Migration Readiness System

**Module:** SWE6304 – Emerging Technologies  
**Programme:** UGMI – BSc (Hons) Computing Top-up, Level 6  
**Specialism:** Data Engineering

---

## 1. System Overview

UniData Guardian is a Python-based prototype designed to assess the quality of university academic datasets and evaluate their readiness for potential migration into another information system.

The prototype processes three synthetic datasets: students, courses and enrolments. It identifies data-quality problems, generates remediation recommendations, stores source records in a local SQLite staging database, verifies database records, produces a migration-readiness assessment, generates a data-quality dashboard and performs data risk analysis.

The system is designed to support data-quality assessment, data governance and decision-making. It does not perform an actual university system migration or automatically modify source records.

## 2. System Architecture

The prototype follows a modular, sequential data-processing architecture. Each component performs a specific task and generates outputs used by subsequent components.

### 2.1 Architecture Diagram

```text
+--------------------------------------+
|          INPUT DATASETS              |
|                                      |
|  students.csv                        |
|  courses.csv                         |
|  enrolments.csv                      |
+------------------+-------------------+
                   |
                   v
+--------------------------------------+
|          DATA PROFILING              |
|                                      |
|  Record counts                       |
|  Column information                  |
|  Missing values                      |
|  Duplicate key values                |
+------------------+-------------------+
                   |
                   v
+--------------------------------------+
|       DATA QUALITY VALIDATION        |
|                                      |
|  Missing-value detection             |
|  Duplicate identification            |
|  Email validation                    |
|  CGPA validation                     |
|  Referential integrity checks        |
+------------------+-------------------+
                   |
                   v
+--------------------------------------+
|       REMEDIATION REPORT             |
|                                      |
|  Issue classification                |
|  Priority assignment                 |
|  Responsible team                    |
|  Recommended actions                 |
+------------------+-------------------+
                   |
                   v
+--------------------------------------+
|       SQLITE STAGING DATABASE        |
|                                      |
|  staging_students                    |
|  staging_courses                     |
|  staging_enrolments                  |
+------------------+-------------------+
                   |
                   v
+--------------------------------------+
|       DATABASE VERIFICATION          |
|                                      |
|  Table existence checks              |
|  Record count verification           |
+------------------+-------------------+
                   |
                   v
+--------------------------------------+
|       MIGRATION READINESS            |
|                                      |
|  Quality issue assessment            |
|  Staging record assessment           |
|  Readiness status                    |
+------------------+-------------------+
                   |
                   v
+--------------------------------------+
|        DATA QUALITY DASHBOARD        |
|                                      |
|  Overall quality summary             |
|  Dataset statistics                  |
|  Issue priorities                    |
|  Migration readiness status          |
+------------------+-------------------+
                   |
                   v
+--------------------------------------+
|          DATA RISK ANALYSIS          |
|                                      |
|  Issue-row rate calculation          |
|  Priority distribution               |
|  Dataset-wise risk analysis          |
|  Overall risk classification         |
+--------------------------------------+
                   |
                   v
+--------------------------------------+
|          GENERATED REPORTS           |
|                                      |
|  Profiling report                    |
|  Quality report                      |
|  Remediation report                  |
|  Migration readiness report          |
|  Dashboard report                    |
|  Risk analysis report                |
+--------------------------------------+
```

The diagram represents the logical processing workflow. The dashboard and risk analysis are separate reporting components that use generated reports and available dataset statistics.

## 3. System Components

### 3.1 Input Data Management

The system uses three synthetic CSV datasets representing university academic information.

- Students: contains student identifiers, names, email addresses, departments and CGPA values.
- Courses: contains course identifiers, course names, departments and credit hours.
- Enrolments: contains enrolment identifiers, student references, course references, academic years and enrolment statuses.

Synthetic data allows the prototype to demonstrate realistic data-quality scenarios without processing confidential student information.

### 3.2 Data Profiling

The data profiling component examines the structure and basic characteristics of each dataset.

It reports record counts, column counts, missing values and duplicate key values. This provides an initial understanding of dataset quality before detailed validation.

**Implementation file:** `src/data_profiling.py`

**Output file:** `reports/data_profiling_report.txt`

### 3.3 Data Quality Validation

The validation component applies predefined data-quality rules to identify common problems.

These include missing values, duplicate student identifiers, invalid email formats, CGPA values outside the permitted range, duplicate student-course enrolments and references to students or courses that do not exist.

The component generates a structured CSV report containing detected issues. Original input datasets remain unchanged.

**Implementation file:** `src/data_quality.py`

**Output file:** `reports/data_quality_report.csv`

### 3.4 Remediation Recommendations

The remediation component evaluates identified issues and assigns priorities, responsible teams and recommended actions.

This helps demonstrate how a university data team could organise and prioritise data-quality improvements before considering migration.

The component provides recommendations only. It does not automatically repair records.

**Implementation file:** `src/remediation_report.py`

**Output file:** `reports/remediation_report.csv`

### 3.5 SQLite Staging Database

The database component loads the original CSV records into three SQLite staging tables:

- `staging_students`
- `staging_courses`
- `staging_enrolments`

The staging database provides a structured local storage environment for the prototype. All source records are loaded, including records containing identified quality issues.

The database staging process does not mean that all records have passed data-quality validation.

**Implementation file:** `src/database_loader.py`

**Database file:** `unidata_guardian.db`

### 3.6 Database Verification

The verification component checks whether the expected staging tables exist and whether their record counts match the source datasets.

This provides basic evidence that the database loading process completed successfully.

**Implementation file:** `src/verify_database.py`

### 3.7 Migration Readiness Assessment

The migration readiness component reviews the quality report and staging database counts.

It produces a readiness status based on the identified quality issues. In the current test scenario, the result is NOT READY because nine data-quality issue entries have been detected.

This is an assessment of potential migration readiness, not an actual migration operation.

**Implementation file:** `src/migration_readiness.py`

**Output file:** `reports/migration_readiness_report.txt`

### 3.8 Data Quality Dashboard

The dashboard brings together key information from the quality report, remediation report and staging database.

It presents total records, detected issues, priority classifications, dataset statistics and migration readiness status.

**Implementation file:** `src/data_quality_dashboard.py`

**Output file:** `reports/data_quality_dashboard.txt`

### 3.9 Data Risk Analysis

The data risk analysis component evaluates the quality and priority information generated by the earlier processing stages.

It calculates the overall issue-row rate by comparing detected issue entries with the total number of source records. It also calculates the high-priority share and analyses issue-row rates separately for students, courses and enrolments.

The component applies predefined classification rules to assign an overall risk level. The current sample produces a HIGH risk classification because high-priority issues are present.

The issue-row rate is not the percentage of unique affected records. A single record may contribute more than one issue entry.

The risk classification is rule-based and does not use a trained machine-learning model.

**Implementation file:** `src/data_risk_analysis.py`

**Output file:** `reports/data_risk_analysis.txt`

## 4. Complete Pipeline Execution

The complete system can be executed through a single Python command:

`py src\run_pipeline.py`

The pipeline coordinates the following eight components:

1. Data profiling.
2. Data quality validation.
3. Remediation reporting.
4. SQLite database loading.
5. Database verification.
6. Migration readiness assessment.
7. Data quality dashboard generation.
8. Data risk analysis.

The pipeline provides a repeatable process for assessing the supplied datasets. It also coordinates the execution of individual modules and their report outputs.

## 5. Technologies Used

| Technology | Role in the Prototype |
|---|---|
| Python | Main programming language and pipeline execution |
| Pandas | CSV processing, data profiling and validation |
| SQLite | Local staging database |
| CSV | Input datasets and structured reports |
| Python unittest | Automated software testing |

### 5.1 Relationship with Selected Emerging Technologies

**AI and Data Science**

The prototype demonstrates data-science-related activities through data profiling, structured validation, issue identification, risk calculations and reporting. Its current validation and risk-classification approaches are rule-based; it does not contain a trained machine-learning model. Machine-learning-based anomaly detection is a possible future enhancement.

**Digital Transformation and Industry 4.0**

The system supports the wider digital-transformation objective of improving the reliability and management of institutional data. It demonstrates how structured data assessment can support better information management and future digital-system integration. It does not implement a complete Industry 4.0 infrastructure.

**Cloud Services**

The current implementation uses local CSV files and an SQLite database. Cloud deployment is not part of the working prototype. A future version could use cloud storage and computing services to support larger datasets, controlled access, backup and availability.

## 6. Current Prototype Results

The current synthetic datasets and successful automated pipeline test produce the following expected results:

| Measurement | Result |
|---|---:|
| Student records | 7 |
| Course records | 4 |
| Enrolment records | 8 |
| Total records examined | 19 |
| Data-quality issue entries | 9 |
| Student-related issue entries | 5 |
| Course-related issue entries | 0 |
| Enrolment-related issue entries | 4 |
| High-priority issues | 7 |
| Medium-priority issues | 2 |
| Review-priority issues | 0 |
| Issue-row rate | 47.37% |
| High-priority share | 77.78% |
| Overall risk classification | HIGH |
| Automated tests passed | 43 |
| Migration readiness | NOT READY |

The dataset-wise issue-row rates are:

- Students: 71.43%
- Courses: 0.00%
- Enrolments: 50.00%

All three SQLite staging tables were verified successfully, with their expected record counts confirmed.

The NOT READY migration result demonstrates that the prototype can identify quality problems that should be addressed before a potential migration.

The HIGH risk classification reflects the presence of high-priority issues under the implemented risk rules. The issue-row rate should not be interpreted as a unique-record failure percentage because multiple issues may be associated with one record.

The automated test suite completed with 43 passing tests and no failures in the latest recorded execution.

## 7. Limitations and Future Enhancements

The current prototype has several limitations:

- It uses synthetic datasets rather than live university records.
- Validation relies on predefined rules rather than trained AI or machine-learning models.
- Risk classification uses predefined conditions and priority information.
- The database operates locally through SQLite.
- The remediation component provides recommendations but does not automatically correct records.
- The prototype assesses migration readiness but does not perform an actual system migration.
- It does not currently integrate with live university information systems.
- It does not currently deploy its services or database to a cloud environment.

Future development could introduce machine-learning-based anomaly detection, cloud-hosted data storage, role-based access controls, enhanced audit logging, larger datasets and integration with university information systems.

These enhancements could improve scalability, analytical capability, security and institutional integration in a future version.

## 8. Conclusion

UniData Guardian demonstrates a modular approach to university academic data-quality assessment and migration-readiness evaluation. By combining Python-based processing, Pandas, SQLite, structured reporting, rule-based risk analysis and automated testing, the prototype provides a practical demonstration of how data-quality problems can be identified, prioritised and assessed.

The integrated pipeline combines eight processing and reporting components. The latest automated test execution completed successfully with 43 passing tests and no failures, providing evidence that the implemented components operate together as intended within the defined prototype scope.

The system provides a foundation for future development involving AI-based analytics, cloud services and wider institutional digital transformation.