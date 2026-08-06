Architecture:

Analysis -> Research -> Generation (Final output: Report in docx, pdf or md format)

This workflow is designed using LangGraph
This is an Agentic Workflow
We will keep human intervention also in the Workflow
LLM will be central brain of the workflow


- ANALYSIS - 
    START ---> Create an Analyst (LLM - Analyst belongs to any domain) <---> Human in loop (Manually verify and provide feedback to analyst)

- RESEARCH - SUBGRAPH -> Processing Unit - Detailed Research

    SUBGRAPH:
        - __start__ : Start node of subgraph
 
        - __generate_questions__: Generate multiple questions based on a variety of tools (web search, kb, db, wiki, etc)
 
        - __generate_answers__: Combine answers of multiple questions from multiple tools if answer not satisfied go back to   generate_questions
 
        - __saving_data__ : Saving the data (in S3 etc)

- GENERATION - Final Node (write_section) is going to connect the processing unit for given input and provide 3 outputs
    - write_conclusion
    - write_introduction       - All three nodes are connected to final_write node (Finalizing report) - End of the project
    - write_report

Usecases of this Application:

1. Pharma industry 
    Drug Research 

2. Finance
    Market Research
    Risk Assessment

3. Academics/ Education
    Research Papaer
    Course Content

4. Media/Journalism
    Interview preparation
    Fact-Checking