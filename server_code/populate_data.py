import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables
import datetime

@anvil.server.callable
def populate_facilities():
  """Populate facilities table"""
  facilities_data = [
    ("NELC", "NELC"),
    ("Irrigon", "IRRIGON"),
    ("Umatilla", "UMATILLA"),
    ("Umatilla MOD", "UMATILLA_MOD"),
    ("Pine Tree", "PINETREE"),
    ("HCSR Building A", "HCSR_A"),
    ("HCSR Building B", "HCSR_B"),
    ("HCSR Building C", "HCSR_C"),
    ("HCSR Building D1 & D2", "HCSR_D"),
    ("HCSR Building E1 & E2", "HCSR_E"),
    ("CW", "CW"),
    ("DCEL", "DCEL"),
    ("HCDC", "HCDC"),
    ("Airport Way", "AIRPORT"),
    ("Main Office", "MAIN"),
    ("Annex", "ANNEX"),
    ("AOC/Bus Barn", "BUSBARN")
  ]
  for name, code in facilities_data:
    app_tables.facilities.add_row(
      name=name,
      location_code=code,
      notes=""
    )
  return "Facilities added!"

@anvil.server.callable
def update_facility_types():
  """Add facility types to existing facilities"""
  childcare_facilities = [
    "NELC", "Irrigon", "Umatilla", "Umatilla MOD", "Pine Tree",
    "HCSR Building A", "HCSR Building B", "HCSR Building C",
    "HCSR Building D1 & D2", "HCSR Building E1 & E2",
    "CW", "HCDC", "Airport Way"
  ]
  office_facilities = ["Main Office", "Annex", "DCEL"]
  maintenance_facilities = ["AOC/Bus Barn"]

  for name in childcare_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "childcare"

  for name in office_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "office"

  for name in maintenance_facilities:
    facility = app_tables.facilities.get(name=name)
    if facility:
      facility['facility_type'] = "maintenance"

  return "Facility types updated!"

@anvil.server.callable
def clear_templates():
  """Clear all existing templates"""
  for row in app_tables.inspection_templates.search():
    row.delete()
  return "Templates cleared!"

@anvil.server.callable
def populate_weekly_comprehensive():
  """Populate comprehensive weekly templates"""
  weekly_items = {
    'building_systems': [
      "Check HVAC units for unusual noises or temperature issues",
      "Inspect electrical panels for tripped breakers",
      "Check for water leaks in restrooms, kitchens, and common areas",
      "Test thermostats for proper operation",
      "Verify emergency lighting is functional",
      "Check boilers for proper pressure and ignition",
      "Inspect water heaters for correct temperature settings",
      "Test occupancy sensors and automated lighting controls"
    ],
    'common_areas': [
      "Inspect hallways for scuffed floors or lighting failures",
      "Check restrooms for leaks, clogs, or broken fixtures",
      "Test cafeteria equipment for safe operation (warmers, refrigerators, dishwashers)",
      "Inspect drinking fountains for water quality and pressure",
      "Check entryways for slipping hazards during wet weather"
    ],
    'outdoor_areas': [
      "Check playground structures for visible damage or loose fasteners",
      "Inspect parking lot for hazards and trip risks",
      "Check exterior lighting functionality (walkways, parking lots)",
      "Inspect outdoor stairwells for secure handrails",
      "Review fencing and gate integrity around playgrounds"
    ],
    'emergency_systems': [
      "Test fire alarms and smoke detectors",
      "Verify emergency exits are well-lit and unobstructed",
      "Check exit signage for functionality and visibility",
      "Confirm all doors lock and latch properly",
      "Test security cameras and access control panels"
    ]
  }
  for category, items in weekly_items.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="weekly",
        category=category,
        item_description=item,
        order=order
      )
  return "Weekly templates added!"

@anvil.server.callable
def populate_monthly_comprehensive():
  """Populate comprehensive monthly templates"""
  monthly_items = {
    'building_systems': [
      "Inspect HVAC units - check temperature regulation and unusual noises",
      "Replace or clean HVAC air filters according to manufacturer guidelines",
      "Check boiler pressure levels and proper ignition",
      "Test electrical panels for tripped breakers, overheating, or loose wiring",
      "Inspect all lighting fixtures and replace burnt-out bulbs or damaged ballasts",
      "Test occupancy sensors and automated lighting controls",
      "Flush water systems to prevent sediment buildup",
      "Verify water heaters operating at correct temperature settings",
      "Inspect insulation around pipes and mechanical equipment",
      "Confirm thermostats and control systems are calibrated correctly",
      "Check for pollutants, hazards and toxins accessible to children",
      "Inspect ventilation systems for proper airflow"
    ],
    'classrooms': [
      "Inspect flooring for loose tiles, damaged carpet, and tripping hazards",
      "Check windows for proper opening/closing and safety latches",
      "Verify classroom lighting levels and replace flickering or failed fixtures",
      "Inspect desks, chairs, and tables for stability and damage",
      "Test whiteboards and projectors for proper calibration",
      "Check all electrical outlets and power strips for safe operation",
      "Inspect HVAC vents for blockages caused by furniture or materials",
      "Ensure storage cabinets and shelving are secure and anchored",
      "Test classroom AV systems, speakers, and cables for clarity",
      "Inspect for any choking, strangulation, electrical, or drowning hazards",
      "Check that cribs, cots, feeding chairs meet CPSC/ASTM standards",
      "Verify play equipment is accessible only to age-appropriate children"
    ],
    'common_areas': [
      "Inspect hallways for floor damage or lighting failures",
      "Check cafeteria equipment (warmers, refrigerators, dishwashers) for safe operation",
      "Inspect restrooms for leaks, clogged drains, loose fixtures, broken hand dryers",
      "Test drinking fountains for water quality and pressure",
      "Inspect stairwells for secure handrails and non-slip treads",
      "Check entryways for slipping hazards",
      "Inspect cafeteria food preparation areas for cleanliness",
      "Check that toileting/diapering areas are separated from food prep areas",
      "Verify areas are clean and free from pests"
    ],
    'outdoor_areas': [
      "Check playground structures for loose fasteners or damaged surfaces",
      "Inspect playground surfacing for proper depth and evenness",
      "Verify playground equipment meets CPSC/ASTM standards",
      "Inspect sports fields for uneven ground, drainage issues, damaged turf",
      "Inspect outdoor lighting including walkway and parking lot fixtures",
      "Review fencing and gate integrity around playgrounds and athletic areas",
      "Check for hazards posed by bodies of water or vehicular traffic proximity",
      "Inspect outdoor play equipment for age-appropriate separation (infants/toddlers from preschoolers)"
    ],
    'emergency_systems': [
      "Test fire alarms, smoke detectors, and pull stations",
      "Inspect fire extinguishers for correct pressure and expiration dates",
      "Verify emergency exits are well-lit and unobstructed",
      "Inspect exit signage for functionality and visibility",
      "Check gym equipment (hoops, bleachers, mats) for wear and mechanical issues",
      "Test security cameras and access control panels",
      "Confirm all exterior and interior doors lock and latch properly",
      "Test emergency lighting and backup power systems",
      "Inspect PA systems for clarity and campus-wide coverage",
      "Verify alarm panels communicate properly with monitoring providers",
      "Check fire doors for automatic closing and proper latch function",
      "Verify fully-equipped and up-to-date first aid kits are accessible",
      "Check appropriate fire safety supplies are available"
    ],
    'safety_documentation': [
      "Log all inspections in digital system with date/time stamps",
      "Review emergency evacuation maps for accuracy and posting",
      "Verify child-specific health care and food allergy action plans are accessible",
      "Confirm food allergies are posted prominently where food is served",
      "Review incident reports and identify recurring safety issues"
    ]
  }
  for category, items in monthly_items.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="monthly",
        category=category,
        item_description=item,
        order=order
      )
  return "Monthly templates added!"

@anvil.server.callable
def populate_seasonal_comprehensive():
  """Populate comprehensive seasonal templates"""
  seasonal_summer = {
    'building_systems': [
      "Deep clean all classrooms, hallways, restrooms, and cafeterias",
      "Strip and refinish floors and perform full carpet extraction",
      "Disinfect all high-touch surfaces campus-wide",
      "Conduct full HVAC servicing (coils, filters, refrigerant, thermostats)",
      "Inspect and repair roof membranes, flashing, and drainage",
      "Inspect insulation, caulking, and thermal seals",
      "Service all mechanical equipment and perform preventive maintenance",
      "Repaint interior walls, doors, and high-traffic areas"
    ],
    'outdoor_areas': [
      "Service playground equipment and resurface where needed",
      "Reseal parking lots and repaint exterior lines",
      "Repair cracked sidewalks and exterior handrails",
      "Inspect and repair sports field irrigation systems",
      "Aerate and overseed sports fields as needed",
      "Trim trees and remove dead branches",
      "Inspect exterior walls and foundations for cracks",
      "Power wash exterior surfaces and entryways"
    ],
    'safety_systems': [
      "Complete annual fire safety inspection and certification",
      "Test all emergency lighting and backup generators",
      "Inspect and service fire extinguishers",
      "Update emergency contact lists and evacuation procedures",
      "Conduct comprehensive safety audit of all facilities"
    ]
  }

  seasonal_fall = {
    'building_systems': [
      "Test and tune heating systems (boilers, furnaces, radiators)",
      "Check for carbon monoxide leaks and inspect flues",
      "Replace HVAC filters before heating season",
      "Inspect insulation, caulking, and thermal seals",
      "Replace worn weather stripping on doors and windows",
      "Test thermostats and heating controls for proper operation",
      "Inspect pipes for proper insulation to prevent freezing",
      "Verify emergency generators and backup power systems operational"
    ],
    'outdoor_areas': [
      "Clean gutters and downspouts to prevent blockages and ice dams",
      "Inspect roof for weather-related damage or loose shingles",
      "Verify snow-removal equipment is operational",
      "Inspect exterior lighting for early sunsets and storm seasons",
      "Check outdoor water systems and winterize as needed",
      "Inspect walkways for winter slip hazards",
      "Stockpile ice melt and snow removal supplies"
    ],
    'safety_systems': [
      "Test heating system safety controls",
      "Inspect emergency exits for winter accessibility",
      "Update winter weather emergency procedures",
      "Check that emergency supplies include winter-specific items"
    ]
  }

  seasonal_winter = {
    'building_systems': [
      "Test and tune heating systems (boilers, furnaces, radiators)",
      "Check for carbon monoxide leaks and inspect flues",
      "Inspect heating system efficiency and performance",
      "Inspect insulation, caulking, and thermal seals",
      "Check weather stripping on doors and windows",
      "Test thermostats and heating controls for proper operation",
      "Inspect pipes for proper insulation to prevent freezing",
      "Verify emergency generators and backup power systems operational"
    ],
    'outdoor_areas': [
      "Inspect gutters and downspouts for ice buildup",
      "Check roof for snow load and ice dam formation",
      "Verify snow-removal equipment is functional",
      "Inspect exterior lighting during winter conditions",
      "Check outdoor water systems remain winterized",
      "Inspect walkways for ice and snow hazards",
      "Verify ice melt supplies are stocked"
    ],
    'safety_systems': [
      "Test heating system safety controls",
      "Inspect emergency exits remain accessible during winter",
      "Review winter weather emergency procedures",
      "Check that emergency supplies include winter-specific items",
      "Test emergency lighting during short daylight hours"
    ]
  }

  seasonal_spring = {
    'outdoor_areas': [
      "Aerate, seed, and repair sports fields",
      "Inspect and repair irrigation systems",
      "Trim trees and remove fallen branches",
      "Refresh playground surfacing after winter compaction",
      "Inspect playground equipment for winter damage",
      "Repair winter damage to parking lots and sidewalks",
      "Check exterior walls and foundations for winter-related cracks",
      "Clean and inspect outdoor drainage systems"
    ],
    'building_systems': [
      "Transition HVAC from heating to cooling mode",
      "Inspect roof and gutters for winter damage",
      "Check weather seals and caulking for damage",
      "Test cooling systems before summer heat",
      "Inspect exterior paint and siding for damage"
    ],
    'pest_safety': [
      "Conduct campus-wide pest inspections and treatments",
      "Seal potential pest entry points in kitchens and storage rooms",
      "Inspect outdoor areas for pest nesting sites",
      "Review pest control procedures with staff"
    ],
    'safety_systems': [
      "Update safety equipment including first-aid kits",
      "Check AED units for battery life and functionality",
      "Inspect fire extinguishers and replace expired units",
      "Review and update emergency contact information",
      "Conduct spring safety drills"
    ]
  }

  # Add seasonal summer
  for category, items in seasonal_summer.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="seasonal_summer",
        category=category,
        item_description=item,
        order=order
      )

  # Add seasonal fall
  for category, items in seasonal_fall.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="seasonal_fall",
        category=category,
        item_description=item,
        order=order
      )

  # Add seasonal winter
  for category, items in seasonal_winter.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="seasonal_winter",
        category=category,
        item_description=item,
        order=order
      )

  # Add seasonal spring
  for category, items in seasonal_spring.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="seasonal_spring",
        category=category,
        item_description=item,
        order=order
      )

  return "Seasonal templates added!"

@anvil.server.callable
def get_all_facilities():
  """Get all facilities"""
  return list(app_tables.facilities.search())

@anvil.server.callable
def create_inspection(facility, inspection_type):
  """Create a new inspection"""
  inspection = app_tables.inspections.add_row(
    facility=facility,
    inspection_type=inspection_type,
    inspection_date=datetime.datetime.now().date(),
    inspector=anvil.users.get_user(),
    completed=False
  )
  return inspection

@anvil.server.callable
def resolve_inspection_item(item, user, notes=""):
  """Mark an inspection item as resolved"""
  item['resolved'] = True
  item['resolved_date'] = datetime.datetime.now()
  item['resolved_by'] = user
  item['resolution_notes'] = notes
  return "Item marked as resolved"

@anvil.server.callable
def delete_inspection(inspection):
  """Delete an inspection and all its items"""
  for item in app_tables.inspection_items.search(inspection=inspection):
    item.delete()
  inspection.delete()
  return "Inspection deleted"

@anvil.server.callable
def is_user_admin(user):
  """Check if user is an admin"""
  if not user:
    return False
  try:
    return user['role'] == 'admin'
  except:
    return False

# ────────────────────────────────────────────────
# ASSIGNMENT FUNCTIONS - COMPLETE WITH ALL FIXES
# ────────────────────────────────────────────────

@anvil.server.callable
def get_all_users():
  """Return list of (email, user_row) for dropdowns"""
  users = list(app_tables.users.search())
  return [(u['email'] or "No email", u) for u in users]

@anvil.server.callable
def assign_inspection(assigned_to, facility, inspection_type, due_date, notes=""):
  """Assign an inspection task to a user"""
  current_user = anvil.users.get_user()

  # Validate due date is not in the past
  if due_date < datetime.date.today():
    raise Exception("Cannot assign inspection with due date in the past")

  # Create assigned inspection record
  assignment = app_tables.assigned_inspections.add_row(
    user=assigned_to,
    facility=facility,
    inspection_type=inspection_type,
    due_date=due_date,
    status='pending',
    completed=False,
    notes=notes or "",
    assigned_by=current_user,
    assigned_at=datetime.datetime.now()
  )

  return assignment

@anvil.server.callable
def get_my_assignments(user_obj):
  """Get assignments for a specific user"""
  # Get all assignments for this user
  assignments = list(app_tables.assigned_inspections.search(
    user=user_obj
  ))

  # Update overdue status
  today = datetime.date.today()
  for assignment in assignments:
    try:
      if assignment['status'] == 'pending' and assignment['due_date'] < today:
        assignment['status'] = 'overdue'
    except:
      pass

  return assignments

@anvil.server.callable
def get_all_assignments():
  """Get all assignments for admin dashboard"""
  current_user = anvil.users.get_user()
  if not is_user_admin(current_user):
    raise Exception("Only admins can view all assignments")

  assignments = list(app_tables.assigned_inspections.search())

  # Update overdue status
  today = datetime.date.today()
  for assignment in assignments:
    try:
      if assignment['status'] == 'pending' and assignment['due_date'] < today:
        assignment['status'] = 'overdue'
    except:
      pass

  return assignments

@anvil.server.callable
def mark_assignment_in_progress(assignment, inspection):
  """Mark an assignment as in progress"""
  assignment['status'] = 'in_progress'
  assignment['completed_inspection'] = inspection

  # Log warning if assigned user is different from inspector
  try:
    if assignment['user'] != inspection['inspector']:
      print(f"Warning: Assignment for {assignment['user']['email']} completed by {inspection['inspector']['email']}")
  except:
    pass

@anvil.server.callable
def mark_assignment_completed(assignment):
  """Mark an assignment as completed"""
  assignment['status'] = 'completed'
  assignment['completed'] = True

@anvil.server.callable
def delete_assignment(assignment):
  """Delete an assignment (admin only)"""
  current_user = anvil.users.get_user()
  if not is_user_admin(current_user):
    raise Exception("Only admins can delete assignments")

  assignment.delete()
  return "Assignment deleted"

# ────────────────────────────────────────────────
# PHOTO FUNCTIONS
# ────────────────────────────────────────────────

@anvil.server.callable
def get_inspection_photos(inspection):
  """Return list of all photos for a given inspection"""
  items = app_tables.inspection_items.search(inspection=inspection)
  return [item['photo'] for item in items if item['photo']]
  @anvil.server.callable
  def populate_additional_inspections():
    """Populate additional inspection types"""

  # ═══════════════════════════════════════════════════════════
  # SPRING DEEP CLEAN (Annual)
  # ═══════════════════════════════════════════════════════════
  spring_deep_clean = {
    'building_systems': [
      "Window washing - interior surfaces all rooms",
      "Window washing - exterior surfaces accessible areas",
      "Light fixture deep cleaning - remove covers and clean all fixtures",
      "Air vent cleaning - remove covers and vacuum/wipe all vents",
      "Inspect window screens for damage and clean",
      "Clean ceiling fans and high surfaces",
      "Deep clean baseboards and trim throughout facility"
    ],
    'common_areas': [
      "Verify carpet cleaning supplies stocked at site (cleaner, brushes, chemicals)",
      "Check carpet cleaning equipment functional",
      "Review carpet cleaning schedule posted and current",
      "Inspect carpets for deep stains requiring professional attention",
      "Deep clean all tile and hard surface floors",
      "Clean and organize storage closets",
      "Sanitize all high-touch surfaces facility-wide"
    ]
  }

  for category, items in spring_deep_clean.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="spring_deep_clean",
        category=category,
        item_description=item,
        order=order
      )

  # ═══════════════════════════════════════════════════════════
  # FALL WINTER PREP (Annual)
  # ═══════════════════════════════════════════════════════════
  fall_winter_prep = {
    'winter_supplies': [
      "Verify adequate salt/ice melt stockpiled (minimum 50 lbs per site)",
      "Check ice melt storage - dry location, properly sealed",
      "Inspect snow shovels for damage (minimum 2 per site)",
      "Verify ice scrapers and de-icer spray available",
      "Check winter floor mats present at all entrances",
      "Verify sand/traction material available if needed"
    ],
    'emergency_prep': [
      "Check emergency supply kit fully stocked",
      "Verify flashlights functional with fresh batteries",
      "Check emergency contact lists current and posted",
      "Inspect emergency blankets/warmth supplies",
      "Verify emergency heating plan documented",
      "Check emergency water supply (1 gallon per person minimum)"
    ],
    'facility_winterization': [
      "Inspect weather stripping on all exterior doors",
      "Check window seals for drafts",
      "Verify all exterior hose bibs shut off and drained",
      "Inspect roof drainage for ice dam prevention",
      "Check insulation around pipes in vulnerable areas"
    ]
  }

  for category, items in fall_winter_prep.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="fall_winter_prep",
        category=category,
        item_description=item,
        order=order
      )

  # ═══════════════════════════════════════════════════════════
  # WINTER SAFETY MONTHLY (During winter months)
  # ═══════════════════════════════════════════════════════════
  winter_safety_monthly = {
    'safety_equipment': [
      "Test all carbon monoxide detectors - verify alarm sounds",
      "Check CO detector batteries and replace if needed",
      "Verify CO detector expiration dates (replace if expired)",
      "Document CO detector test results with date/time",
      "Inspect space heaters for damage or wear",
      "Verify space heaters have 3-foot clearance from combustibles",
      "Check space heater power cords for damage",
      "Ensure space heaters have automatic shutoff feature working",
      "Verify space heaters plugged directly into wall (no extension cords)"
    ],
    'winter_maintenance': [
      "Check ice/snow removal equipment functional",
      "Verify salt/ice melt supply adequate",
      "Inspect walkways and parking lots for ice hazards",
      "Check for ice dams on roof edges",
      "Verify heating system operating efficiently",
      "Check for frozen pipes in vulnerable areas",
      "Inspect entrance mats for ice/snow tracking"
    ]
  }

  for category, items in winter_safety_monthly.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="winter_safety_monthly",
        category=category,
        item_description=item,
        order=order
      )

  # ═══════════════════════════════════════════════════════════
  # KITCHEN FOOD SAFETY MONTHLY
  # ═══════════════════════════════════════════════════════════
  kitchen_food_safety = {
    'cleaning_sanitation': [
      "Deep clean all kitchen equipment (ovens, microwaves, refrigerators)",
      "Clean and sanitize all food prep surfaces",
      "Deep clean floors, walls, and ceilings in kitchen area",
      "Clean and sanitize all sinks and faucets",
      "Clean exhaust hoods and filters",
      "Sanitize all utensils, dishes, and food service items",
      "Clean and organize dry storage areas",
      "Check for and eliminate any pest entry points"
    ],
    'temperature_monitoring': [
      "Review refrigerator temperature logs (should be 40°F or below)",
      "Review freezer temperature logs (should be 0°F or below)",
      "Calibrate thermometers used for food safety",
      "Check food holding temperatures during service",
      "Verify proper cooling procedures documented",
      "Test hot water temperature at handwashing sinks (100°F minimum)"
    ],
    'equipment_safety': [
      "Calibrate food thermometers",
      "Check refrigerator/freezer door seals",
      "Inspect food storage containers for cracks/damage",
      "Verify all equipment operating at correct temperatures",
      "Check dishwasher sanitizing temperature (180°F or chemical equivalent)",
      "Inspect garbage disposal operation"
    ],
    'health_compliance': [
      "Verify all staff food handler cards current",
      "Check posted handwashing signs present and visible",
      "Review food safety policies with kitchen staff",
      "Verify cleaning schedules posted and followed",
      "Check first aid kit in kitchen area fully stocked",
      "Review allergen procedures and posted allergen information",
      "Verify proper food storage (FIFO - First In First Out)",
      "Check date labeling on all stored foods"
    ]
  }

  for category, items in kitchen_food_safety.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="kitchen_food_safety",
        category=category,
        item_description=item,
        order=order
      )

  # ═══════════════════════════════════════════════════════════
  # EVENT INSPECTION (As-needed before/after events)
  # ═══════════════════════════════════════════════════════════
  event_inspection = {
    'pre_event_safety': [
      "Inspect event space for trip hazards",
      "Verify emergency exits accessible and unobstructed",
      "Check fire extinguishers accessible",
      "Inspect electrical outlets and cords for safety",
      "Verify adequate lighting for event",
      "Check HVAC system working for event occupancy",
      "Inspect tables and chairs for stability"
    ],
    'event_setup': [
      "Verify event setup matches approved plan",
      "Check occupancy limits posted and will be followed",
      "Inspect food service areas if applicable",
      "Verify restrooms clean and stocked",
      "Check that parking area is safe and well-lit"
    ],
    'post_event_inspection': [
      "Inspect facility for any damage from event",
      "Document any repairs needed from event use",
      "Verify all equipment returned to proper locations",
      "Check that facility has been cleaned properly",
      "Inspect for any lost and found items",
      "Review any incidents that occurred during event"
    ]
  }

  for category, items in event_inspection.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="event_inspection",
        category=category,
        item_description=item,
        order=order
      )

  # ═══════════════════════════════════════════════════════════
  # STORM DAMAGE ASSESSMENT (As-needed after severe weather)
  # ═══════════════════════════════════════════════════════════
  storm_damage = {
    'exterior_assessment': [
      "Inspect roof for damage (missing shingles, leaks)",
      "Check gutters and downspouts for damage or blockage",
      "Inspect exterior walls for damage",
      "Check windows for cracks or broken panes",
      "Inspect doors for damage or water intrusion",
      "Check fencing for damage or fallen sections",
      "Inspect playground equipment for storm damage",
      "Check parking lot and walkways for debris or damage"
    ],
    'interior_assessment': [
      "Check for water intrusion or leaks",
      "Inspect ceilings for water damage or stains",
      "Check electrical systems safe to operate",
      "Verify HVAC system operational",
      "Inspect for broken windows from interior",
      "Check for any structural damage"
    ],
    'safety_hazards': [
      "Check for downed power lines near facility",
      "Inspect trees for damage or hanging limbs",
      "Verify no gas leaks detected",
      "Check for flooding in or around facility",
      "Document all safety hazards found",
      "Create priority list for repairs"
    ]
  }

  for category, items in storm_damage.items():
    for order, item in enumerate(items):
      app_tables.inspection_templates.add_row(
        inspection_type="storm_damage",
        category=category,
        item_description=item,
        order=order
      )

  return "Additional inspections added: Spring Deep Clean, Fall Winter Prep, Winter Safety Monthly, Kitchen Food Safety, Event Inspection, Storm Damage Assessment"

  @anvil.server.callable
  def get_incomplete_inspections(user):
    """Get all incomplete inspections for a user"""
  incomplete = list(app_tables.inspections.search(
    inspector=user,
    completed=False
  ))

  # Sort by most recent first
  incomplete.sort(key=lambda x: x['inspection_date'], reverse=True)

  return incomplete

@anvil.server.callable
def delete_incomplete_inspection(inspection):
  """Delete an incomplete inspection and all its items"""
  # Delete all items first
  for item in app_tables.inspection_items.search(inspection=inspection):
    item.delete()

  # Delete the inspection
  inspection.delete()

  return "Incomplete inspection deleted"