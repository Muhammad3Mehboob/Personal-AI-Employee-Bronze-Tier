"""
Planner for AI Employee

Implements Claude reasoning loop that creates Plan.md files for complex tasks.
This implements the planner functionality as described in the Silver tier requirements.
"""

import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
import os
from typing import Dict, Any, List

class Planner:
    """Creates detailed Plan.md files for complex tasks."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.done = self.vault_path / 'Done'

        # Create directories if they don't exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.plans.mkdir(parents=True, exist_ok=True)
        self.pending_approval.mkdir(parents=True, exist_ok=True)
        self.done.mkdir(parents=True, exist_ok=True)

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'planner_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

    def analyze_task_complexity(self, task_description: str) -> Dict[str, Any]:
        """Analyze a task to determine if it requires a detailed plan."""
        # Check for complexity indicators
        complexity_indicators = [
            'and', 'then', 'after', 'before', 'multiple', 'steps', 'complex', 'research',
            'coordinate', 'contact', 'schedule', 'organize', 'prepare', 'implement', 'setup'
        ]

        # Count complexity indicators
        word_count = len(task_description.split())
        complexity_score = 0
        for indicator in complexity_indicators:
            if indicator.lower() in task_description.lower():
                complexity_score += 1

        # Determine if plan is needed based on complexity
        needs_plan = (
            word_count > 20 or  # Long description
            complexity_score > 2 or  # Multiple complexity indicators
            any(phrase in task_description.lower() for phrase in [
                'multiple steps', 'series of', 'first then', 'in order to'
            ])
        )

        return {
            'needs_plan': needs_plan,
            'complexity_score': complexity_score,
            'word_count': word_count,
            'has_subtasks': complexity_score > 1
        }

    def create_plan(self, task_description: str, constraints: Dict[str, Any] = None) -> str:
        """Create a detailed plan for a complex task."""
        # Generate a unique plan name
        timestamp = int(time.time())
        plan_filename = f'PLAN_{timestamp}.md'
        plan_file = self.plans / plan_filename

        # Analyze the task
        analysis = self.analyze_task_complexity(task_description)

        # Determine plan type based on task content
        plan_type = self._identify_plan_type(task_description)

        # Create plan structure
        plan_content = self._generate_plan_content(
            task_description,
            plan_type,
            constraints or {},
            analysis
        )

        plan_file.write_text(plan_content)
        self.logger.info(f"Created plan: {plan_filename}")

        return str(plan_file)

    def _identify_plan_type(self, task_description: str) -> str:
        """Identify the type of plan needed."""
        desc_lower = task_description.lower()

        if any(keyword in desc_lower for keyword in ['meeting', 'appointment', 'schedule', 'calendar']):
            return 'scheduling'
        elif any(keyword in desc_lower for keyword in ['email', 'contact', 'communicate', 'message']):
            return 'communication'
        elif any(keyword in desc_lower for keyword in ['research', 'investigate', 'analyze', 'study']):
            return 'research'
        elif any(keyword in desc_lower for keyword in ['create', 'develop', 'build', 'make']):
            return 'development'
        elif any(keyword in desc_lower for keyword in ['organize', 'arrange', 'coordinate', 'manage']):
            return 'organization'
        else:
            return 'general'

    def _generate_plan_content(self, task_description: str, plan_type: str, constraints: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        """Generate the content for a plan."""
        # Define plan templates based on type
        templates = {
            'scheduling': self._generate_scheduling_plan,
            'communication': self._generate_communication_plan,
            'research': self._generate_research_plan,
            'development': self._generate_development_plan,
            'organization': self._generate_organization_plan,
            'general': self._generate_general_plan
        }

        # Get the appropriate template function
        template_func = templates.get(plan_type, templates['general'])

        # Generate the plan content
        return template_func(task_description, constraints, analysis)

    def _generate_scheduling_plan(self, task_description: str, constraints: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        """Generate a scheduling plan."""
        timeline = constraints.get('timeline', 'flexible')
        participants = constraints.get('participants', 'not specified')
        resources = constraints.get('resources', 'not specified')

        return f"""---
type: plan
created: {datetime.now().isoformat()}
status: pending
plan_type: scheduling
estimated_duration: {timeline}
---

# Scheduling Plan

## Objective
{task_description}

## Success Criteria
- Event/meeting scheduled successfully
- All participants confirmed
- Resources allocated as needed

## Timeline
- **Start:** [To be determined]
- **Target Completion:** {timeline}
- **Critical Milestones:** [To be identified]

## Required Actions
- [ ] Identify available time slots
- [ ] Check participant availability
- [ ] Reserve necessary resources
- [ ] Send invitations
- [ ] Confirm attendance
- [ ] Send reminders
- [ ] Prepare agenda/materials

## Participants
- {participants}

## Resources Needed
- {resources}

## Potential Obstacles
- Conflicting schedules
- Unavailable resources
- Last-minute cancellations

## Mitigation Strategies
- Have backup dates ready
- Prepare virtual alternatives
- Set early confirmation deadlines

## Approval Required
- [ ] Review with stakeholders before sending invites
- [ ] Confirm budget/resources if applicable

## Next Steps
Move to execution phase once approved.
"""

    def _generate_communication_plan(self, task_description: str, constraints: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        """Generate a communication plan."""
        audience = constraints.get('audience', 'not specified')
        tone = constraints.get('tone', 'professional')
        channels = constraints.get('channels', 'not specified')

        return f"""---
type: plan
created: {datetime.now().isoformat()}
status: pending
plan_type: communication
estimated_duration: 1-3 days
---

# Communication Plan

## Objective
{task_description}

## Success Criteria
- Message delivered to intended audience
- Desired response achieved
- Professional standards maintained

## Audience
- {audience}

## Communication Approach
- **Tone:** {tone}
- **Channels:** {channels}
- **Timing:** Optimal engagement windows

## Required Actions
- [ ] Draft initial message/content
- [ ] Review for clarity and tone
- [ ] Get approval if required
- [ ] Send message via appropriate channel
- [ ] Monitor for responses
- [ ] Follow up as needed
- [ ] Document outcomes

## Key Messages
- [To be developed based on objective]

## Timeline
- **Draft Completion:** [Date]
- **Review & Approval:** [Date]
- **Delivery:** [Date]
- **Follow-up:** [Date]

## Resources Needed
- Access to communication platforms
- Approval authority (if required)
- Template/library of approved messages

## Potential Obstacles
- Message misinterpretation
- Inappropriate timing
- Channel limitations

## Mitigation Strategies
- Test message with small group first
- Consider time zones and schedules
- Have alternative channels ready

## Approval Required
- [ ] Content review before sending
- [ ] Confirm recipient list accuracy

## Next Steps
Execute communication plan after approval.
"""

    def _generate_research_plan(self, task_description: str, constraints: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        """Generate a research plan."""
        scope = constraints.get('scope', 'broad')
        deadline = constraints.get('deadline', 'flexible')
        sources = constraints.get('sources', 'various')

        return f"""---
type: plan
created: {datetime.now().isoformat()}
status: pending
plan_type: research
estimated_duration: {deadline}
---

# Research Plan

## Objective
{task_description}

## Success Criteria
- Comprehensive information gathered
- Reliable sources cited
- Actionable insights provided

## Research Scope
- **Focus Area:** {scope}
- **Deadline:** {deadline}
- **Primary Sources:** {sources}

## Required Actions
- [ ] Define specific research questions
- [ ] Identify relevant sources
- [ ] Collect preliminary information
- [ ] Evaluate source credibility
- [ ] Organize findings systematically
- [ ] Analyze data for insights
- [ ] Prepare summary report
- [ ] Cite all sources properly

## Research Methodology
- Literature review
- Data collection
- Comparative analysis
- Expert consultation (if needed)

## Resources Needed
- Access to databases and libraries
- Research tools and software
- Time allocation for deep work

## Timeline
- **Planning Phase:** [Date range]
- **Data Collection:** [Date range]
- **Analysis Phase:** [Date range]
- **Reporting Phase:** [Date range]

## Potential Obstacles
- Limited access to sources
- Information overload
- Conflicting data points

## Mitigation Strategies
- Diversify source portfolio
- Use systematic evaluation criteria
- Maintain organized research log

## Quality Assurance
- Cross-reference key findings
- Verify critical facts
- Ensure balanced perspective

## Approval Required
- [ ] Review methodology before starting
- [ ] Confirm scope alignment

## Next Steps
Begin research phase after approval.
"""

    def _generate_development_plan(self, task_description: str, constraints: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        """Generate a development plan."""
        deadline = constraints.get('deadline', 'flexible')
        team = constraints.get('team', 'not specified')
        budget = constraints.get('budget', 'not specified')

        return f"""---
type: plan
created: {datetime.now().isoformat()}
status: pending
plan_type: development
estimated_duration: {deadline}
---

# Development Plan

## Objective
{task_description}

## Success Criteria
- Deliverable completed to specifications
- Quality standards met
- Deadline and budget adhered to

## Project Parameters
- **Deadline:** {deadline}
- **Team:** {team}
- **Budget:** {budget}

## Required Actions
- [ ] Define project scope and requirements
- [ ] Create detailed specifications
- [ ] Develop work breakdown structure
- [ ] Assign responsibilities
- [ ] Set up development environment
- [ ] Begin development sprints
- [ ] Conduct regular reviews
- [ ] Perform testing and QA
- [ ] Deploy deliverable
- [ ] Document process and outcomes

## Development Phases
1. **Planning & Design**
2. **Implementation**
3. **Testing & Refinement**
4. **Deployment**
5. **Documentation**

## Resources Needed
- Development tools and licenses
- Infrastructure access
- Team time allocation
- Quality assurance support

## Timeline
- **Planning:** [Date range]
- **Development:** [Date range]
- **Testing:** [Date range]
- **Deployment:** [Date range]

## Risk Management
- **Technical Risks:** [Identify and mitigate]
- **Resource Risks:** [Identify and mitigate]
- **Timeline Risks:** [Identify and mitigate]

## Quality Assurance
- Code reviews
- Automated testing
- User acceptance testing
- Performance validation

## Approval Required
- [ ] Review project scope and timeline
- [ ] Confirm resource allocation
- [ ] Approve budget (if applicable)

## Next Steps
Initiate planning phase after approval.
"""

    def _generate_organization_plan(self, task_description: str, constraints: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        """Generate an organization plan."""
        deadline = constraints.get('deadline', 'flexible')
        scale = constraints.get('scale', 'small')

        return f"""---
type: plan
created: {datetime.now().isoformat()}
status: pending
plan_type: organization
estimated_duration: {deadline}
---

# Organization Plan

## Objective
{task_description}

## Success Criteria
- Task/system organized efficiently
- Processes streamlined
- Productivity improved

## Organization Parameters
- **Deadline:** {deadline}
- **Scale:** {scale}

## Required Actions
- [ ] Assess current state
- [ ] Identify improvement opportunities
- [ ] Design new structure/processes
- [ ] Plan implementation sequence
- [ ] Prepare resources for transition
- [ ] Execute organization changes
- [ ] Train relevant parties
- [ ] Monitor effectiveness
- [ ] Adjust as needed

## Organizational Areas
- [To be identified based on objective]

## Timeline
- **Assessment Phase:** [Date range]
- **Design Phase:** [Date range]
- **Implementation Phase:** [Date range]
- **Optimization Phase:** [Date range]

## Resources Needed
- Time for assessment and planning
- Tools for organization (software, supplies)
- Cooperation from affected parties

## Potential Challenges
- Resistance to change
- Temporary disruption during transition
- Learning curve for new processes

## Mitigation Strategies
- Communicate benefits clearly
- Provide adequate training and support
- Implement changes gradually when possible

## Success Metrics
- Improved efficiency measures
- Reduced time to complete tasks
- Better organization visibility

## Approval Required
- [ ] Review proposed changes
- [ ] Confirm resource allocation

## Next Steps
Begin assessment phase after approval.
"""

    def _generate_general_plan(self, task_description: str, constraints: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        """Generate a general plan."""
        priority = constraints.get('priority', 'normal')
        deadline = constraints.get('deadline', 'flexible')

        return f"""---
type: plan
created: {datetime.now().isoformat()}
status: pending
plan_type: general
estimated_duration: {deadline}
priority: {priority}
---

# General Plan

## Objective
{task_description}

## Success Criteria
- Objective achieved successfully
- Quality standards met
- Timeline and resources respected

## Project Parameters
- **Priority:** {priority}
- **Deadline:** {deadline}

## Required Actions
- [ ] Break down task into manageable components
- [ ] Identify necessary resources
- [ ] Determine sequence of operations
- [ ] Set checkpoints and milestones
- [ ] Execute planned actions
- [ ] Monitor progress regularly
- [ ] Adjust approach as needed
- [ ] Complete final deliverables
- [ ] Document outcomes and lessons learned

## Timeline
- **Phase 1:** [Define and plan] - [Date range]
- **Phase 2:** [Execute] - [Date range]
- **Phase 3:** [Review and finalize] - [Date range]

## Resources Needed
- [To be identified based on specific requirements]

## Risk Assessment
- **High Risk Factors:** [Identify and monitor]
- **Medium Risk Factors:** [Plan for mitigation]
- **Contingency Plans:** [Prepare alternatives]

## Quality Assurance
- Regular progress reviews
- Quality checkpoints
- Stakeholder feedback incorporation

## Approval Required
- [ ] Review approach and timeline
- [ ] Confirm resource availability

## Next Steps
Proceed with implementation after approval.
"""

    def process_needs_action_for_planning(self):
        """Process items in Needs_Action that require detailed planning."""
        # Look for complex tasks in Needs_Action that need planning
        complex_task_files = []

        # Find files that seem to indicate complex tasks needing planning
        for file_path in self.needs_action.glob('*.md'):
            content = file_path.read_text(encoding='utf-8')

            # Check if this task is complex enough to need a plan
            analysis = self.analyze_task_complexity(content)
            if analysis['needs_plan']:
                complex_task_files.append((file_path, content))

        # Create plans for complex tasks
        for file_path, content in complex_task_files:
            try:
                # Create a plan for this complex task
                plan_path = self.create_plan(content)

                # Move the original task file to Done since a plan has been created
                done_path = self.done / file_path.name
                file_path.rename(done_path)

                self.logger.info(f"Created plan for complex task: {file_path.name}")
            except Exception as e:
                self.logger.error(f"Error creating plan for {file_path.name}: {e}")

    def run(self, check_interval: int = 600):  # Check every 10 minutes
        """Main run loop for the planner."""
        self.logger.info(f'Starting Planner (checking every {check_interval}s)')
        while True:
            try:
                self.process_needs_action_for_planning()
            except Exception as e:
                self.logger.error(f'Error in Planner: {e}')

            time.sleep(check_interval)


def main():
    """Main function to start the Planner."""
    # Get vault path from environment variable or use default
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')

    # Create and start the Planner
    planner = Planner(vault_path)

    print(f"Starting Planner...")
    print(f"Vault path: {vault_path}")
    print("Press Ctrl+C to stop")

    try:
        planner.run()
    except KeyboardInterrupt:
        print("\nStopping Planner...")


if __name__ == "__main__":
    main()