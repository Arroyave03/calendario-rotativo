<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

This is a Python Flask web application for team schedule rotation management.

## Project Context

- **Domain**: Workforce scheduling and rotation management
- **Technology Stack**: Python, Flask, HTML/CSS, JavaScript
- **Business Logic**: Complex scheduling algorithms with constraints and rotation fairness

## Code Guidelines

- Use clear variable names that reflect the business domain (e.g., `teleperformance_team`, `daily_capacity`)
- Implement proper error handling for scheduling conflicts
- Follow Flask best practices for route organization
- Use datetime objects for all date/time operations
- Implement validation for scheduling constraints
- Create modular functions for different scheduling algorithms

## Key Business Rules

- Tuesday is mandatory for all 15 team members
- Friday rotation must be fair and systematic
- Each team category has specific work day requirements
- Daily capacity limits must be respected
- Schedule should optimize for team member preferences when possible
