"""Store finding details in the existing inspection item notes field."""

PREFIX = 'Post-rain finding\nLocation: '


def pack_finding(response):
  location = ' '.join((response.get('location') or '').splitlines()).strip()
  severity = response.get('severity') or ''
  follow_up = ' '.join((response.get('follow_up') or '').splitlines()).strip()
  notes = response.get('notes') or ''
  if not any((location, severity, follow_up, notes)):
    return ''
  return f'{PREFIX}{location}\nSeverity: {severity}\nWork order or follow-up: {follow_up}\nNotes: {notes}'


def unpack_finding(notes):
  text = notes or ''
  details = dict(notes=text, location='', severity=None, follow_up='')
  if not text.startswith(PREFIX):
    return details
  location, sep1, remainder = text[len(PREFIX):].partition('\nSeverity: ')
  severity, sep2, remainder = remainder.partition('\nWork order or follow-up: ')
  follow_up, sep3, body = remainder.partition('\nNotes: ')
  if sep1 and sep2 and sep3 and severity in ('', 'Minor', 'Moderate', 'Severe'):
    return dict(notes=body, location=location, severity=severity or None, follow_up=follow_up)
  return details
