from flask import Flask, render_template, request, jsonify
from datetime import datetime, timedelta
import json
import random
import os

app = Flask(__name__)

# Add JSON filter for templates
@app.template_filter('tojson')
def to_json(value):
    return json.dumps(value)

# Team data structure
TEAM_DATA = {
    'teleperformance': {
        'members': ['Frank', 'Miguel', 'Sebas', 'Aury', 'Salomon', 'Samuel', 'Clara', 'Camilo'],
        'office_days': 3,
        'house_work_days': 2,
        'renting_days': 1
    },
    'house_work': {
        'members': ['Gloria', 'Cris', 'Fredy', 'Sergio', 'Deysy'],
        'office_days': 2,
        'house_work_days': 0,
        'renting_days': 0
    },
    'renting': {
        'members': ['Fer', 'Chechito'],
        'office_days': 1,
        'house_work_days': 0,
        'renting_days': 0
    }
}

# Daily capacity constraints
DAILY_CAPACITY = {
    'monday': 6,
    'tuesday': 15,  # All team
    'wednesday': 5,
    'thursday': 6,
    'friday': 4
}

# Data storage configuration
DATA_DIR = 'data'
SCHEDULE_HISTORY_FILE = os.path.join(DATA_DIR, 'schedule_history.json')
ROTATION_STATE_FILE = os.path.join(DATA_DIR, 'rotation_state.json')

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

def load_json_file(filepath, default_value=None):
    """Load JSON data from file, return default if file doesn't exist"""
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error reading {filepath}: {e}")
    return default_value if default_value is not None else {}

def save_json_file(filepath, data):
    """Save data to JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except IOError as e:
        print(f"Error saving {filepath}: {e}")
        return False

class ScheduleGenerator:
    def __init__(self):
        self.all_members = []
        for category in TEAM_DATA.values():
            self.all_members.extend(category['members'])
        
        # Load persistent data
        self.load_rotation_state()
        self.schedule_history = load_json_file(SCHEDULE_HISTORY_FILE, {})
    
    def get_week_dates(self, start_date):
        """Get all weekday dates for a given week"""
        dates = {}
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']
        for i, day in enumerate(days):
            dates[day] = start_date + timedelta(days=i)
        return dates
    
    def get_member_category(self, member):
        """Get the category of a team member"""
        for category, data in TEAM_DATA.items():
            if member in data['members']:
                return category
        return None
    
    def get_available_members_for_day(self, day, member_day_counts):
        """Get members who can work on a specific day based on their category limits"""
        available = []
        
        for member in self.all_members:
            category = self.get_member_category(member)
            if not category:
                continue
                
            # Get category work day limits
            if category == 'teleperformance':
                max_days = 3  # Can work 3 days including Tuesday
            elif category == 'house_work':
                max_days = 2  # Can work 2 days including Tuesday
            elif category == 'renting':
                max_days = 1  # Only Tuesday - no other days
            else:
                max_days = 1
            
            # Renting members only work on Tuesday
            if category == 'renting' and day != 'tuesday':
                continue
                
            # Check if member hasn't exceeded their work day limit
            current_days = member_day_counts.get(member, 0)
            if current_days < max_days:
                available.append(member)
        
        return available
    
    def generate_weekly_schedule(self, week_start_date):
        """Generate a complete weekly schedule respecting work day limits"""
        # Check if we already have a schedule for this week
        existing_schedule = self.load_schedule(week_start_date)
        if existing_schedule:
            return existing_schedule
        
        schedule = {
            'monday': [],
            'tuesday': self.all_members.copy(),  # All team on Tuesday
            'wednesday': [],
            'thursday': [],
            'friday': []
        }
        
        # Track how many days each member is working
        member_day_counts = {member: 1 for member in self.all_members}  # Everyone works Tuesday
        
        # Generate schedule for other days
        other_days = ['monday', 'wednesday', 'thursday', 'friday']
        
        for day in other_days:
            available_members = self.get_available_members_for_day(day, member_day_counts)
            selected_members = self.select_members_for_day(day, available_members, week_start_date)
            schedule[day] = selected_members
            
            # Update day counts for selected members
            for member in selected_members:
                member_day_counts[member] += 1
        
        # Save the generated schedule
        self.save_schedule(week_start_date, schedule)
        
        return schedule
    
    def select_members_for_day(self, day, available_members, week_start_date=None):
        """Select members for a specific day based on capacity and category priorities"""
        capacity = DAILY_CAPACITY[day]
        selected = []
        
        if not available_members:
            return selected
        
        # For Friday, use rotation system only among teleperformance and house_work members
        if day == 'friday':
            return self.select_friday_team(available_members, week_start_date)
        
        # Prioritize different categories and add randomness for fairness
        candidates = available_members.copy()
        random.shuffle(candidates)
        
        # Select members ensuring we don't exceed capacity
        for member in candidates:
            if len(selected) < capacity:
                selected.append(member)
        
        return selected
    
    def select_friday_team(self, available_members, week_start_date=None):
        """
        Select exactly 4 members for Friday with improved fairness algorithm.
        Priority: 1) Non-consecutive weeks, 2) Multi-week fairness, 3) Always fill 4 spots
        """
        print(f"DEBUG: select_friday_team called with week_start_date: {week_start_date}")
        
        # Filter out renting members as they only work Tuesday
        eligible_members = [member for member in available_members 
                          if self.get_member_category(member) != 'renting']
        
        if len(eligible_members) < 4:
            print(f"WARNING: Only {len(eligible_members)} eligible members available, returning all")
            return eligible_members
        
        # Get multi-week Friday history for better fairness
        friday_history = self.get_multi_week_friday_history(week_start_date, weeks_back=4)
        last_week_team = friday_history.get('last_week', [])
        
        print(f"DEBUG: Last week's Friday team: {last_week_team}")
        print(f"DEBUG: Friday history (4 weeks): {friday_history}")
        
        # Calculate fairness scores for each eligible member
        member_scores = self.calculate_friday_fairness_scores(eligible_members, friday_history)
        print(f"DEBUG: Member fairness scores: {member_scores}")
        
        # Strategy 1: Try to select 4 members with no consecutive assignments
        non_consecutive_candidates = [m for m in eligible_members if m not in last_week_team]
        
        if len(non_consecutive_candidates) >= 4:
            # We can avoid all consecutive assignments - select best 4 by fairness
            print("DEBUG: Can avoid all consecutive assignments")
            selected = self.select_best_by_fairness(non_consecutive_candidates, member_scores, 4)
        else:
            # Need to allow some consecutive assignments to fill all 4 spots
            print(f"DEBUG: Only {len(non_consecutive_candidates)} non-consecutive candidates available")
            print("DEBUG: Will use all non-consecutive + most fair consecutive members")
            
            selected = non_consecutive_candidates.copy()
            remaining_needed = 4 - len(selected)
            
            # From consecutive candidates, select the most fair ones
            consecutive_candidates = [m for m in eligible_members if m in last_week_team]
            if consecutive_candidates and remaining_needed > 0:
                best_consecutive = self.select_best_by_fairness(
                    consecutive_candidates, member_scores, remaining_needed
                )
                selected.extend(best_consecutive)
            
            # Fallback: if still not enough, add any remaining eligible members
            if len(selected) < 4:
                any_remaining = [m for m in eligible_members if m not in selected]
                needed = 4 - len(selected)
                selected.extend(any_remaining[:needed])
        
        # Ensure we have exactly 4 members
        selected = selected[:4]
        
        # Log results
        consecutive_violations = [m for m in selected if m in last_week_team]
        print(f"DEBUG: Final selection: {selected}")
        print(f"DEBUG: Consecutive violations: {consecutive_violations}")
        print(f"DEBUG: Successfully filled all 4 Friday spots")
        
        # Record this rotation in history
        week_info = {
            'selected_members': selected,
            'date': datetime.now().isoformat(),
            'avoided_repetition': len([m for m in selected if m not in last_week_team]),
            'consecutive_violations': len(consecutive_violations),
            'strict_rotation': len(consecutive_violations) == 0,
            'fairness_scores': {m: member_scores.get(m, 0) for m in selected}
        }
        self.rotation_history.append(week_info)
        
        # Update rotation state
        self.update_rotation_state(selected, eligible_members)
        self.save_rotation_state()
        
        return selected
    
    def get_multi_week_friday_history(self, current_week_start, weeks_back=4):
        """Get Friday team history for multiple weeks for better fairness calculation"""
        if not current_week_start:
            return {'last_week': [], 'history': []}
        
        history = []
        week_teams = {}
        
        for i in range(1, weeks_back + 1):
            past_week = current_week_start - timedelta(days=7 * i)
            past_schedule = self.load_schedule(past_week)
            
            if past_schedule and 'friday' in past_schedule:
                friday_team = past_schedule['friday']
                week_key = f"week_{i}"
                week_teams[week_key] = friday_team
                history.extend(friday_team)
        
        return {
            'last_week': week_teams.get('week_1', []),
            'history': history,
            'week_teams': week_teams
        }
    
    def calculate_friday_fairness_scores(self, eligible_members, friday_history):
        """
        Calculate fairness scores for each member based on recent Friday work.
        Lower score = more fair to select (worked less recently or less frequently).
        """
        scores = {}
        history = friday_history.get('history', [])
        week_teams = friday_history.get('week_teams', {})
        
        for member in eligible_members:
            score = 0
            
            # Count total Friday assignments in recent history
            total_assignments = history.count(member)
            score += total_assignments * 10  # Base penalty for recent work
            
            # Add recency penalties (more recent = higher penalty)
            for week_num in range(1, 5):  # Check last 4 weeks
                week_key = f"week_{week_num}"
                if week_key in week_teams and member in week_teams[week_key]:
                    # More recent weeks get higher penalties
                    recency_penalty = 50 - (week_num * 10)  # Week 1: 40, Week 2: 30, etc.
                    score += recency_penalty
            
            scores[member] = score
        
        return scores
    
    def select_best_by_fairness(self, candidates, member_scores, count_needed):
        """Select the most fair candidates based on their fairness scores"""
        if len(candidates) <= count_needed:
            return candidates.copy()
        
        # Sort by fairness score (lowest first = most fair)
        sorted_candidates = sorted(candidates, key=lambda m: member_scores.get(m, 0))
        return sorted_candidates[:count_needed]
    
    def get_last_friday_team(self, current_week_start=None):
        """Get the members who worked last Friday from schedule history"""
        if not current_week_start:
            return []
        
        # Get previous week's date
        previous_week = current_week_start - timedelta(days=7)
        previous_schedule = self.load_schedule(previous_week)
        
        if not previous_schedule:
            return []
        
        return previous_schedule.get('friday', [])
    
    def select_balanced_team(self, available_members, needed_count):
        """Select a balanced team ensuring category representation"""
        if len(available_members) <= needed_count:
            return available_members.copy()
        
        selected = []
        teleperformance_members = [m for m in available_members 
                                 if self.get_member_category(m) == 'teleperformance']
        house_work_members = [m for m in available_members 
                            if self.get_member_category(m) == 'house_work']
        
        # Ensure representation from both categories if possible
        min_teleperformance = min(2, len(teleperformance_members))
        min_house_work = min(2, len(house_work_members))
        
        # Adjust if we can't meet minimums
        if min_teleperformance + min_house_work > needed_count:
            # Proportional representation
            teleperformance_ratio = len(teleperformance_members) / len(available_members)
            min_teleperformance = max(1, int(needed_count * teleperformance_ratio))
            min_house_work = needed_count - min_teleperformance
        
        # Select from teleperformance
        random.shuffle(teleperformance_members)
        selected.extend(teleperformance_members[:min_teleperformance])
        
        # Select from house work
        random.shuffle(house_work_members)
        selected.extend(house_work_members[:min_house_work])
        
        # Fill remaining spots randomly
        remaining = [m for m in available_members if m not in selected]
        while len(selected) < needed_count and remaining:
            member = random.choice(remaining)
            selected.append(member)
            remaining.remove(member)
        
        return selected
    
    def sort_by_friday_recency(self, members):
        """Sort members by how recently they worked Friday (least recent first)"""
        member_last_friday = {}
        
        # Go through rotation history backwards to find last Friday for each member
        for i, week_info in enumerate(reversed(self.rotation_history[:-1])):  # Exclude current week
            for member in week_info.get('selected_members', []):
                if member in members and member not in member_last_friday:
                    member_last_friday[member] = len(self.rotation_history) - 1 - i
        
        # Members who never worked Friday get priority (lowest number)
        for member in members:
            if member not in member_last_friday:
                member_last_friday[member] = -1
        
        # Sort by recency (least recent first)
        return sorted(members, key=lambda m: member_last_friday[m])
    
    def update_rotation_state(self, selected_members, eligible_members):
        """Update the rotation state based on current selection"""
        # Update the rotation list to ensure fair distribution over time
        if not self.friday_rotation_list or set(self.friday_rotation_list) != set(eligible_members):
            self.friday_rotation_list = eligible_members.copy()
            random.shuffle(self.friday_rotation_list)
            self.friday_rotation_index = 0
        
        # Find where the selected members are in the rotation list and advance past them
        max_index = 0
        for member in selected_members:
            if member in self.friday_rotation_list:
                index = self.friday_rotation_list.index(member)
                max_index = max(max_index, index)
        
        # Advance rotation index past the latest selected member
        self.friday_rotation_index = (max_index + 1) % len(self.friday_rotation_list)
    
    def validate_schedule(self, schedule, week_start_date=None):
        """Validate that the schedule meets all constraints"""
        errors = []
        
        # Check daily capacity constraints
        for day, members in schedule.items():
            expected_capacity = DAILY_CAPACITY[day]
            if len(members) > expected_capacity:
                errors.append(f"{day.capitalize()}: Expected max {expected_capacity} members, got {len(members)}")
        
        # Check that all members are on Tuesday
        if len(schedule['tuesday']) != 15:
            errors.append("Tuesday must have all 15 team members")
        
        # Check for duplicate assignments on the same day
        for day, members in schedule.items():
            if len(members) != len(set(members)):
                errors.append(f"{day.capitalize()}: Duplicate member assignments detected")
        
        # Check work day limits for each member
        member_day_counts = {}
        for day, members in schedule.items():
            for member in members:
                member_day_counts[member] = member_day_counts.get(member, 0) + 1
        
        for member, day_count in member_day_counts.items():
            category = self.get_member_category(member)
            if category == 'teleperformance' and day_count > 3:
                errors.append(f"{member} (Teleperformance): Working {day_count} days, max allowed is 3")
            elif category == 'house_work' and day_count > 2:
                errors.append(f"{member} (House Work): Working {day_count} days, max allowed is 2")
            elif category == 'renting' and day_count > 1:
                errors.append(f"{member} (Renting): Working {day_count} days, max allowed is 1 (Tuesday only)")
        
        # Check that renting members only work on Tuesday
        renting_members = TEAM_DATA['renting']['members']
        for day in ['monday', 'wednesday', 'thursday', 'friday']:
            for member in schedule[day]:
                if member in renting_members:
                    errors.append(f"{member} (Renting): Cannot work on {day.capitalize()}, only allowed on Tuesday")
        
        # Check for consecutive Friday violations
        if week_start_date:
            consecutive_violations = self.check_consecutive_friday_violations(schedule, week_start_date)
            for member in consecutive_violations:
                errors.append(f"CONSECUTIVE FRIDAY VIOLATION: {member} worked last Friday and is scheduled again this Friday")
        
        return errors
    
    def load_rotation_state(self):
        """Load Friday rotation state from persistent storage"""
        rotation_data = load_json_file(ROTATION_STATE_FILE, {
            'friday_rotation_index': 0,
            'friday_rotation_list': [],
            'rotation_history': []
        })
        
        self.friday_rotation_index = rotation_data.get('friday_rotation_index', 0)
        self.friday_rotation_list = rotation_data.get('friday_rotation_list', [])
        self.rotation_history = rotation_data.get('rotation_history', [])
        
        # If rotation list is empty, initialize it
        if not self.friday_rotation_list:
            eligible_members = [member for member in self.all_members 
                              if self.get_member_category(member) != 'renting']
            self.friday_rotation_list = eligible_members.copy()
            random.shuffle(self.friday_rotation_list)
            self.save_rotation_state()
    
    def save_rotation_state(self):
        """Save Friday rotation state to persistent storage"""
        rotation_data = {
            'friday_rotation_index': self.friday_rotation_index,
            'friday_rotation_list': self.friday_rotation_list,
            'rotation_history': self.rotation_history,
            'last_updated': datetime.now().isoformat()
        }
        save_json_file(ROTATION_STATE_FILE, rotation_data)
    
    def get_week_key(self, week_start_date):
        """Generate a unique key for a week"""
        return week_start_date.strftime('%Y-%m-%d')
    
    def save_schedule(self, week_start_date, schedule):
        """Save a schedule to persistent storage"""
        week_key = self.get_week_key(week_start_date)
        self.schedule_history[week_key] = {
            'schedule': schedule,
            'created_at': datetime.now().isoformat(),
            'week_start': week_start_date.isoformat()
        }
        save_json_file(SCHEDULE_HISTORY_FILE, self.schedule_history)
    
    def load_schedule(self, week_start_date):
        """Load a schedule from persistent storage"""
        week_key = self.get_week_key(week_start_date)
        return self.schedule_history.get(week_key, {}).get('schedule', None)
    
    def get_members_not_worked_recently(self, members, weeks_back=2):
        """Get members who haven't worked Friday in the last N weeks"""
        if len(self.rotation_history) < weeks_back:
            return members.copy()  # If not enough history, all are eligible
        
        recent_workers = set()
        for week_info in self.rotation_history[-weeks_back:]:
            recent_workers.update(week_info.get('selected_members', []))
        
        return [member for member in members if member not in recent_workers]
    
    def check_consecutive_friday_violations(self, schedule, week_start_date):
        """Check if current Friday selection violates consecutive week rule"""
        friday_team = schedule.get('friday', [])
        if not friday_team:
            return []
        
        # Get previous week's schedule
        previous_week = week_start_date - timedelta(days=7)
        previous_schedule = self.load_schedule(previous_week)
        
        if not previous_schedule:
            return []  # No previous week to compare
        
        previous_friday = previous_schedule.get('friday', [])
        violations = [member for member in friday_team if member in previous_friday]
        
        return violations

# Global schedule generator instance
schedule_generator = ScheduleGenerator()

@app.route('/')
def index():
    """Main page displaying the current week schedule"""
    today = datetime.now()
    # Get Monday of current week
    monday = today - timedelta(days=today.weekday())
    
    week_dates = schedule_generator.get_week_dates(monday)
    schedule = schedule_generator.generate_weekly_schedule(monday)
    
    return render_template('index.html', 
                         schedule=schedule, 
                         week_dates=week_dates,
                         team_data=TEAM_DATA,
                         daily_capacity=DAILY_CAPACITY)

@app.route('/generate_schedule', methods=['POST'])
def generate_schedule():
    """Generate a new schedule for a specific week"""
    data = request.get_json()
    week_start = datetime.strptime(data.get('week_start', ''), '%Y-%m-%d')
    
    week_dates = schedule_generator.get_week_dates(week_start)
    schedule = schedule_generator.generate_weekly_schedule(week_start)
    
    # Validate the schedule
    errors = schedule_generator.validate_schedule(schedule, week_start)
    
    return jsonify({
        'schedule': schedule,
        'week_dates': {day: date.strftime('%Y-%m-%d') for day, date in week_dates.items()},
        'errors': errors
    })

@app.route('/regenerate_schedule', methods=['POST'])
def regenerate_schedule():
    """Force regenerate a schedule for a specific week (overwrite existing)"""
    data = request.get_json()
    week_start = datetime.strptime(data.get('week_start', ''), '%Y-%m-%d')
    
    # Remove existing schedule from history
    week_key = schedule_generator.get_week_key(week_start)
    if week_key in schedule_generator.schedule_history:
        del schedule_generator.schedule_history[week_key]
        save_json_file(SCHEDULE_HISTORY_FILE, schedule_generator.schedule_history)
    
    # Generate new schedule
    week_dates = schedule_generator.get_week_dates(week_start)
    schedule = schedule_generator.generate_weekly_schedule(week_start)
    
    # Validate the schedule
    errors = schedule_generator.validate_schedule(schedule, week_start)
    
    return jsonify({
        'schedule': schedule,
        'week_dates': {day: date.strftime('%Y-%m-%d') for day, date in week_dates.items()},
        'errors': errors,
        'regenerated': True
    })

@app.route('/team_info')
def team_info():
    """Get team information and statistics"""
    return jsonify({
        'team_data': TEAM_DATA,
        'daily_capacity': DAILY_CAPACITY,
        'total_members': len(schedule_generator.all_members)
    })

@app.route('/schedule_history')
def get_schedule_history():
    """Get all saved schedules"""
    return jsonify({
        'history': schedule_generator.schedule_history,
        'rotation_state': {
            'current_index': schedule_generator.friday_rotation_index,
            'rotation_list': schedule_generator.friday_rotation_list,
            'history_count': len(schedule_generator.rotation_history)
        }
    })

@app.route('/reset_rotation', methods=['POST'])
def reset_rotation():
    """Reset the Friday rotation system"""
    # Reset rotation state
    eligible_members = [member for member in schedule_generator.all_members 
                       if schedule_generator.get_member_category(member) != 'renting']
    schedule_generator.friday_rotation_list = eligible_members.copy()
    random.shuffle(schedule_generator.friday_rotation_list)
    schedule_generator.friday_rotation_index = 0
    schedule_generator.rotation_history = []
    
    # Save the reset state
    schedule_generator.save_rotation_state()
    
    return jsonify({
        'message': 'Rotation system reset successfully',
        'new_rotation_list': schedule_generator.friday_rotation_list
    })

@app.route('/test_friday_rotation')
def test_friday_rotation():
    """Test endpoint to debug Friday rotation logic"""
    from datetime import datetime, timedelta
    
    # Test with current week and next week
    current_week = datetime.now()
    current_week = current_week - timedelta(days=current_week.weekday())  # Get Monday
    
    next_week = current_week + timedelta(days=7)
    
    # Generate current week schedule
    current_schedule = schedule_generator.generate_weekly_schedule(current_week)
    next_schedule = schedule_generator.generate_weekly_schedule(next_week)
    
    # Check for consecutive violations
    current_friday = current_schedule.get('friday', [])
    next_friday = next_schedule.get('friday', [])
    violations = [member for member in next_friday if member in current_friday]
    
    test_result = {
        'current_week': current_week.strftime('%Y-%m-%d'),
        'next_week': next_week.strftime('%Y-%m-%d'),
        'current_friday': current_friday,
        'next_friday': next_friday,
        'consecutive_violations': violations,
        'test_passed': len(violations) == 0
    }
    
    return jsonify(test_result)

@app.route('/clear_all_data', methods=['POST'])
def clear_all_data():
    """Clear all schedule history and rotation data for testing"""
    schedule_generator.schedule_history = {}
    schedule_generator.rotation_history = []
    schedule_generator.friday_rotation_index = 0
    
    # Reset rotation list
    eligible_members = [member for member in schedule_generator.all_members 
                       if schedule_generator.get_member_category(member) != 'renting']
    schedule_generator.friday_rotation_list = eligible_members.copy()
    random.shuffle(schedule_generator.friday_rotation_list)
    
    # Save cleared state
    save_json_file(SCHEDULE_HISTORY_FILE, {})
    schedule_generator.save_rotation_state()
    
    return jsonify({'message': 'All data cleared successfully'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
