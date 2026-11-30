"""Fetch dashboard summaries without sending row objects or photos."""

from collections import Counter

import anvil.server
import anvil.users
from anvil.tables import app_tables

from .inspection_workflow import OPTIONS, current_user
from .populate_data import delete_inspection, resolve_inspection_item


@anvil.server.callable
def dashboard_data():
  user = current_user()
  is_admin = user['role'] == 'admin'
  names = {key: label for label, key in OPTIONS}
  facilities = [(row['name'], row.get_id()) for row in app_tables.facilities.search()]
  inspections = {}
  for row in app_tables.inspections.search(completed=True):
    facility = row['facility']
    if facility:
      key = row.get_id()
      date = row['inspection_date']
      inspections[key] = {
        'id': key, 'facility_id': facility.get_id(), 'facility': facility['name'],
        'type': names.get(row['inspection_type'], row['inspection_type'] or 'Inspection'),
        'date': date.isoformat() if date else '', 'admin': is_admin,
      }

  counts = Counter()
  findings = []
  if inspections:
    for item in app_tables.inspection_items.search():
      inspection = item['inspection']
      summary = inspections.get(inspection.get_id()) if inspection else None
      if not summary:
        continue
      counts[summary['id']] += 1
      if item['resolved'] or item['status'] not in ('urgent', 'needs_attention', 'good'):
        continue
      template = item['template_item']
      if template:
        findings.append({
          'id': item.get_id(), 'facility_id': summary['facility_id'], 'facility': summary['facility'],
          'item': template['item_description'], 'notes': item['notes'] or '',
          'inspection_type': summary['type'], 'inspection_date': summary['date'],
          'status': item['status'], 'has_photo': bool(item['photo']), 'admin': is_admin,
        })
  for key, summary in inspections.items():
    summary['count'] = counts[key]
  findings.sort(key=lambda item: item['status'] != 'urgent')
  return {
    'admin': is_admin, 'facilities': sorted(facilities, key=lambda pair: (pair[0] or '').lower()),
    'inspections': sorted(inspections.values(), key=lambda row: row['date'], reverse=True),
    'findings': findings,
  }


@anvil.server.callable
def dashboard_photo(item_id):
  current_user()
  item = app_tables.inspection_items.get_by_id(item_id)
  if item and item['inspection'] and item['inspection']['completed']:
    return item['photo']
  return None


@anvil.server.callable
def resolve_dashboard_finding(item_id, notes):
  user = current_user()
  if user['role'] != 'admin' or not notes.strip():
    raise ValueError('An administrator must provide a resolution.')
  item = app_tables.inspection_items.get_by_id(item_id)
  if not item:
    raise ValueError('This finding is no longer available.')
  resolve_inspection_item(item, user, notes.strip())


@anvil.server.callable
def delete_dashboard_inspection(inspection_id):
  if current_user()['role'] != 'admin':
    raise ValueError('Only administrators can delete inspections.')
  inspection = app_tables.inspections.get_by_id(inspection_id)
  if not inspection:
    raise ValueError('This inspection is no longer available.')
  delete_inspection(inspection)


@anvil.server.callable
def assignment_options():
  if current_user()['role'] != 'admin':
    raise ValueError('Only administrators can assign inspections.')
  users = [(row['email'] or 'No email', row) for row in app_tables.users.search()]
  facilities = [(row['name'], row) for row in app_tables.facilities.search()]
  return {
    'users': sorted(users, key=lambda pair: pair[0].lower()),
    'facilities': sorted(facilities, key=lambda pair: (pair[0] or '').lower()),
    'types': OPTIONS,
  }
