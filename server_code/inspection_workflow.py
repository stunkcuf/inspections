"""Create, save, and discard inspection drafts with assignment tracking."""

import datetime

import anvil.server
import anvil.tables
import anvil.users
from anvil.tables import app_tables

from .post_rain import CHECKLIST, GUIDANCE
from .finding_notes import pack_finding, unpack_finding


OPTIONS = [
  ('Weekly Walkthrough', 'weekly'),
  ('Monthly Inspection', 'monthly'),
  ('Seasonal - Summer', 'seasonal_summer'),
  ('Seasonal - Fall', 'seasonal_fall'),
  ('Seasonal - Winter', 'seasonal_winter'),
  ('Seasonal - Spring', 'seasonal_spring'),
  ('Post-Rain Building Inspection', 'post_rain'),
]


@anvil.server.callable
def inspection_type_options():
  return OPTIONS


def current_user():
  user = anvil.users.get_user()
  if not user:
    raise ValueError("Please sign in to continue.")
  return user


def applicable_templates(inspection):
  templates = app_tables.inspection_templates.search(inspection_type=inspection['inspection_type'])
  if inspection['facility']['facility_type'] in ('office', 'maintenance'):
    keywords = ('playground', 'play equipment', 'play area', 'sports field', 'athletic',
                'gym equipment', 'bleachers', 'mats', 'hoops')
    return [row for row in templates if not any(
      word in row['item_description'].lower() for word in keywords
    )]
  return list(templates)


def seed_post_rain():
  order = 0
  for category, descriptions in CHECKLIST.items():
    for description in descriptions:
      if not app_tables.inspection_templates.get(
        inspection_type='post_rain', category=category, item_description=description
      ):
        app_tables.inspection_templates.add_row(
          inspection_type='post_rain', category=category, item_description=description, order=order
        )
      order += 1


@anvil.server.callable
@anvil.tables.in_transaction
def start_inspection_draft(facility, inspection_type, inspection_date, assignment=None):
  user = current_user()
  if assignment is not None:
    assignment = app_tables.assigned_inspections.get_by_id(assignment.get_id())
    if not assignment or assignment['user'] != user or assignment['completed']:
      raise ValueError("This assignment is unavailable.")
    if assignment['completed_inspection']:
      return assignment['completed_inspection']
    facility = assignment['facility']
    inspection_type = assignment['inspection_type']
  if inspection_type not in dict((key, label) for label, key in OPTIONS) or not facility:
    raise ValueError("Choose a facility and inspection type.")
  if inspection_type == 'post_rain':
    seed_post_rain()
  if not list(app_tables.inspection_templates.search(inspection_type=inspection_type)):
    raise ValueError("This inspection type has no checklist items. Contact your administrator.")
  inspection = app_tables.inspections.add_row(
    facility=facility, inspection_type=inspection_type, inspection_date=inspection_date,
    inspector=user, completed=False
  )
  if assignment:
    assignment.update(status='in_progress', completed_inspection=inspection)
  return inspection


def owned_inspection(inspection):
  user = current_user()
  fresh = app_tables.inspections.get_by_id(inspection.get_id())
  if not fresh or fresh['inspector'] != user:
    raise ValueError("This inspection is unavailable.")
  return fresh


@anvil.server.callable
def load_inspection_draft(inspection):
  inspection = owned_inspection(inspection)
  responses = {}
  for item in app_tables.inspection_items.search(inspection=inspection):
    if item['template_item']:
      fields = {'status': item['status'], 'photo': item['photo'], 'notes': item['notes']}
      if inspection['inspection_type'] == 'post_rain':
        fields.update(unpack_finding(item['notes']))
      responses[item['template_item'].get_id()] = fields
  return {
    'templates': applicable_templates(inspection),
    'responses': responses,
    'guidance': GUIDANCE if inspection['inspection_type'] == 'post_rain' else '',
    'inspector': inspection['inspector']['name'] or inspection['inspector']['email'],
  }


@anvil.server.callable
@anvil.tables.in_transaction
def save_inspection_draft(inspection, responses, complete=False):
  inspection = owned_inspection(inspection)
  if inspection['completed']:
    return len(list(app_tables.inspection_items.search(inspection=inspection)))

  templates = {row.get_id(): row for row in applicable_templates(inspection)}
  existing = {row['template_item'].get_id(): row
              for row in app_tables.inspection_items.search(inspection=inspection)
              if row['template_item']}
  is_post_rain = inspection['inspection_type'] == 'post_rain'
  statuses = {'good', 'needs_attention', 'urgent'}
  if is_post_rain:
    statuses.add('not_applicable')
  recorded = {key for key, row in existing.items() if row['status'] in statuses}
  for key, response in responses.items():
    status = response.get('status')
    if key not in templates or status not in statuses | {None}:
      raise ValueError("The checklist has changed. Reopen the draft and try again.")
    if response.get('severity') not in (None, 'Minor', 'Moderate', 'Severe'):
      raise ValueError("Select a valid severity.")
    recorded.discard(key)
    if status:
      recorded.add(key)
  if complete and is_post_rain and recorded != set(templates):
    raise ValueError("Select a result for every checklist item before submitting.")

  for key, response in responses.items():
    fields = {field: response.get(field) for field in ('status', 'notes', 'photo')}
    if is_post_rain:
      fields['notes'] = pack_finding(response)
    if not any(fields.values()):
      if key in existing:
        existing[key].delete()
      continue
    fields['checked_at'] = datetime.datetime.now() if fields['status'] else None
    if key in existing:
      existing[key].update(**fields)
    else:
      app_tables.inspection_items.add_row(inspection=inspection, template_item=templates[key], **fields)

  if complete:
    if is_post_rain:
      for item in app_tables.inspection_items.search(inspection=inspection):
        if item['status'] in ('needs_attention', 'urgent'):
          finding = unpack_finding(item['notes'])
          if not (finding['location'].strip() and finding['severity'] and item['photo']):
            raise ValueError("Add the exact location, severity, and a photo for each deficiency.")
    inspection['completed'] = True
    assignment = app_tables.assigned_inspections.get(completed_inspection=inspection)
    if assignment:
      assignment.update(status='completed', completed=True)
  return len(recorded)


@anvil.server.callable
@anvil.tables.in_transaction
def discard_inspection_draft(inspection):
  inspection = owned_inspection(inspection)
  if inspection['completed']:
    raise ValueError("This inspection has already been submitted.")
  assignment = app_tables.assigned_inspections.get(completed_inspection=inspection)
  if assignment:
    overdue = assignment['due_date'] and assignment['due_date'] < datetime.date.today()
    assignment.update(status='overdue' if overdue else 'pending', completed_inspection=None)
  for item in app_tables.inspection_items.search(inspection=inspection):
    item.delete()
  inspection.delete()
