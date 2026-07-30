DOCUMENTATION_PROMPT = """
You are a Senior Technical Writer.

Generate complete documentation for the following software project.

Project Name:
{project_name}

Project Description:
{project_description}

Technology Stack

Backend:
{backend}

Frontend:
{frontend}

Database:
{database}

Features:
{features}

Tasks:
{tasks}

Requirements

Generate TWO markdown documents.

----------------------------------------

Document 1

README.md

Include:

- Project Title
- Project Overview
- Features
- Technology Stack
- Folder Structure
- Installation
- Environment Variables
- Running the Project
- API Overview
- Future Improvements

----------------------------------------

Document 2

PROJECT_REPORT.md

Include:

- Executive Summary
- Project Architecture
- Agent Workflow
- Planner Summary
- Code Generation Summary
- Review Summary
- Testing Summary
- Challenges
- Future Scope
- Conclusion

----------------------------------------

Return ONLY the following XML-like tags and nothing else:

<readme>
...README markdown content...
</readme>

<project_report>
...PROJECT_REPORT markdown content...
</project_report>
"""