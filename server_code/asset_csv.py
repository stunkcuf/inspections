"""Lossless snapshot transfer for the ticket system's ten-column asset CSV."""

import csv
import io

import anvil
import anvil.server
import anvil.tables
import anvil.users
from anvil.tables import app_tables


COLUMNS = (
  'Name', 'Quantity', 'SerialNumber', 'Location', 'Comments',
  'Manufacturer', 'Supplier', 'Type', 'Assigned To', 'Company'
)


def require_admin():
  user = anvil.users.get_user()
  if not user or user['role'] != 'admin':
    raise ValueError('Only administrators can manage asset CSV files.')


def parse_assets(media):
  try:
    contents = media.get_bytes().decode('utf-8-sig')
  except UnicodeDecodeError:
    raise ValueError('Save the file as UTF-8 CSV and try again.')
  if contents.splitlines() and contents.splitlines()[0].lower() == 'sep=,':
    contents = contents.split('\n', 1)[-1]
  reader = csv.reader(io.StringIO(contents, newline=''), strict=True)
  try:
    if tuple(next(reader, [])) != COLUMNS:
      raise ValueError('The file must use the ticket system’s ten asset columns in their original order.')
    rows = []
    for row in reader:
      if not row:
        continue
      if len(row) != len(COLUMNS) or not row[0].strip():
        raise ValueError(f'CSV row ending on line {reader.line_num} needs a name and all ten columns.')
      rows.append(row)
  except csv.Error as error:
    raise ValueError(f'Invalid CSV near line {reader.line_num}: {error}')
  if not rows:
    raise ValueError('The CSV contains no assets.')
  return rows


@anvil.server.callable
def asset_csv_preview(media):
  require_admin()
  rows = parse_assets(media)
  return {
    'incoming': len(rows), 'existing': len(list(app_tables.ticket_assets.search())),
    'locations': len({row[3] for row in rows if row[3]}),
    'missing_serials': sum(not row[2].strip() for row in rows),
  }


@anvil.server.callable
@anvil.tables.in_transaction
def replace_asset_csv(media):
  require_admin()
  rows = parse_assets(media)
  for asset in app_tables.ticket_assets.search():
    asset.delete()
  for position, values in enumerate(rows):
    app_tables.ticket_assets.add_row(position=position, values=values)
  return len(rows)


@anvil.server.callable
def export_asset_csv():
  require_admin()
  assets = app_tables.ticket_assets.search(anvil.tables.order_by('position'))
  return csv_download('assets.csv', COLUMNS, (row['values'] for row in assets), separator_line=True)


def csv_download(filename, columns, rows, separator_line=False):
  stream = io.StringIO(newline='')
  if separator_line:
    stream.write('sep=,\r\n')
  writer = csv.writer(stream)
  writer.writerow(columns)
  writer.writerows(rows)
  return anvil.BlobMedia('text/csv', stream.getvalue().encode('utf-8-sig'), name=filename)
