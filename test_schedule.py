#!/usr/bin/env python3
"""
Test script to verify the scheduling constraints are working correctly
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import ScheduleGenerator, TEAM_DATA
from datetime import datetime

def test_schedule_constraints():
    """Test that the schedule respects all work day constraints"""
    generator = ScheduleGenerator()
    today = datetime.now()
    monday = today.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Generate a test schedule
    schedule = generator.generate_weekly_schedule(monday)
    
    print("=== SCHEDULE TEST RESULTS ===\n")
    
    # Test 1: Check daily assignments
    for day, members in schedule.items():
        print(f"{day.upper()}: {len(members)} people")
        for member in members:
            category = generator.get_member_category(member)
            print(f"  - {member} ({category})")
        print()
    
    # Test 2: Count work days per member
    member_day_counts = {}
    for day, members in schedule.items():
        for member in members:
            member_day_counts[member] = member_day_counts.get(member, 0) + 1
    
    print("=== WORK DAY COUNTS PER MEMBER ===")
    for category, data in TEAM_DATA.items():
        print(f"\n{category.upper()} TEAM:")
        for member in data['members']:
            days = member_day_counts.get(member, 0)
            max_days = 3 if category == 'teleperformance' else (2 if category == 'house_work' else 1)
            status = "✓" if days <= max_days else "✗"
            print(f"  {status} {member}: {days} days (max: {max_days})")
    
    # Test 3: Validate constraints
    errors = generator.validate_schedule(schedule)
    print(f"\n=== VALIDATION RESULTS ===")
    if errors:
        print("ERRORS FOUND:")
        for error in errors:
            print(f"  ✗ {error}")
    else:
        print("✓ All constraints satisfied!")
    
    # Test 4: Check renting team restrictions
    print(f"\n=== RENTING TEAM CHECK ===")
    renting_members = TEAM_DATA['renting']['members']
    for day in ['monday', 'wednesday', 'thursday', 'friday']:
        renting_on_day = [member for member in schedule[day] if member in renting_members]
        if renting_on_day:
            print(f"✗ Renting members found on {day}: {renting_on_day}")
        else:
            print(f"✓ No renting members on {day}")

if __name__ == "__main__":
    test_schedule_constraints()
