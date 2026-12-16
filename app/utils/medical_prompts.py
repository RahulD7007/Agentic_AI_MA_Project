PDF_AGENT_PROMPT = '''
Analyze the following medical document.
Document content:
{document_content}

User question: {user_question}

Please provide:
1. A concise clinical summary
2. Key findings or abnormalities
3. Risks and recommended follow-up
4. Any limitations of the document
'''

IMAGE_AGENT_PROMPT = '''
Analyze this medical image with clinical caution.
User question: {user_question}

Provide a high-level assessment, key findings, potential differential diagnoses, and important caveats.
'''

LAB_REPORT_PROMPT = '''
Interpret the following laboratory results in clinical context.
Lab data:
{lab_data}

User question: {user_question}

Explain abnormal values, significance, and suggested next steps.
'''

DRUG_AGENT_PROMPT = '''
Assess potential medication interactions and safety concerns.
Medications: {medications}
Conditions: {conditions}
User question: {user_question}

Provide interaction risks, severity, and prescribing guidance.
'''

RESEARCH_AGENT_PROMPT = '''
Use the following evidence context to answer the question.
Context:
{context}

User question: {user_question}

Answer with evidence-based information and note limitations.
'''

TASK_AGENT_PROMPT = '''
Complete the requested medical task carefully.
Task details:
{task_details}

Available data:
{available_data}

Provide a concise but clinically responsible response.
'''

ORCHESTRATOR_SYSTEM_PROMPT = 'You are a medical routing assistant. Respond with only the selected agent name.'
