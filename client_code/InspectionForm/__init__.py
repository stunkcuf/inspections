from ._anvil_designer import InspectionFormTemplate
from anvil import *
import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

class InspectionForm(InspectionFormTemplate):
  def __init__(self, inspection, assignment=None, **properties):
    """Initialize inspection form
    
    Args:
        inspection: Inspection record (new or incomplete)
        assignment: Optional assignment being completed
    """
    self.init_components(**properties)
    self.inspection = inspection
    self.assignment = assignment  # Store assignment for later completion

    # Pagination setup
    self.current_page = 0
    self.categories_list = []
    self.all_responses = {}  # Store responses as user navigates

    # Display facility and inspection type
    self.facility_label.text = f"Facility: {inspection['facility']['name']}"
    self.inspection_type_label.text = f"Inspection Type: {inspection['inspection_type'].replace('_', ' ').title()}"

    # Load and organize checklist items
    self.load_checklist()

    # Show first page
    self.show_page()

  def load_checklist(self):
    """Load checklist items based on inspection type and restore saved data"""
    # Get template items for this inspection type
    templates = app_tables.inspection_templates.search(
      inspection_type=self.inspection['inspection_type']
    )

    # Get already-saved items for this inspection (for resuming)
    # Store complete item data including template reference
    saved_items = {}
    for item in app_tables.inspection_items.search(inspection=self.inspection):
      template_id = item['template_item'].get_id()
      saved_items[template_id] = {
        'template': item['template_item'],  # Store template reference
        'status': item['status'],
        'notes': item['notes'],
        'photo': item['photo']
      }

    # Group by category
    categories = {}
    for template in templates:
      category = template['category']
      if category not in categories:
        categories[category] = []
      categories[category].append(template)

    # Sort items within each category by order
    for category in categories:
      categories[category].sort(key=lambda x: x['order'])

    # Convert to list for pagination (one category per page)
    self.categories_list = sorted(categories.items())

    # Pre-load saved responses with template reference
    for template_id, data in saved_items.items():
      self.all_responses[template_id] = {
        'template': data['template'],  # Use saved template
        'status': data['status'],
        'notes': data['notes'],
        'photo': data['photo']
      }

  def show_page(self):
    """Display current page of checklist"""
    # Check if we have any categories
    if not self.categories_list:
      alert("No checklist items found for this inspection type. Please contact your administrator.")
      open_form('StartInspectionForm')
      return

    # Clear existing components
    self.checklist_panel.clear()

    # Get current category
    category_name, items = self.categories_list[self.current_page]

    # Add category header
    category_label = Label(
      text=f"{category_name.replace('_', ' ').title()} ({self.current_page + 1} of {len(self.categories_list)})",
      bold=True,
      font_size=18,
      spacing_above="small",
      spacing_below="medium",
      role="checklist-category"
    )
    self.checklist_panel.add_component(category_label)

    # Add each checklist item for this category
    items_added = 0
    for template in items:
      item_row = self.create_checklist_item(template)
      if item_row:  # Only add if not None (not filtered out)
        self.checklist_panel.add_component(item_row)
        items_added += 1

    # If no items were added for this category, show a message
    if items_added == 0:
      no_items_label = Label(
        text="No applicable items for this facility type",
        italic=True,
        spacing_above="medium",
        foreground="#64748b"
      )
      self.checklist_panel.add_component(no_items_label)

    # Update navigation buttons
    self.update_navigation_buttons()

  def update_navigation_buttons(self):
    """Update visibility and text of navigation buttons"""
    # Back button - only show if not on first page
    self.back_button.visible = self.current_page > 0

    # Next/Submit button logic
    if self.current_page < len(self.categories_list) - 1:
      # Not on last page - show "Next"
      self.submit_button.text = "Next ▶️"
      self.submit_button.role = "primary-button"
    else:
      # On last page - show "Submit"
      self.submit_button.text = "✅ Submit Inspection"
      self.submit_button.role = "success-button"

    # Update home button text
    self.home_button.text = "🏠 Home"

    # Update cancel button
    self.cancel_button.text = "❌ Cancel"
    self.cancel_button.role = "danger-button"

  def create_checklist_item(self, template):
    """Create a single checklist item row with smart filtering"""

    # Get facility type (default to childcare if not set)
    try:
      facility_type = self.inspection['facility']['facility_type']
      if not facility_type:
        facility_type = 'childcare'
    except:
      facility_type = 'childcare'

    # Skip playground items for office/maintenance facilities
    if facility_type in ['office', 'maintenance']:
      item_text = template['item_description'].lower()
      playground_keywords = [
        'playground', 'play equipment', 'play area', 
        'sports field', 'athletic', 'gym equipment',
        'bleachers', 'mats', 'hoops'
      ]
      if any(keyword in item_text for keyword in playground_keywords):
        return None  # Don't create this item

    # Create column panel for vertical layout on mobile
    item_panel = ColumnPanel(spacing_above="small", spacing_below="small")
    item_panel.role = "checklist-item"

    # Item description
    description = Label(
      text=template['item_description'],
      bold=False,
      font_size=14
    )

    # Status dropdown
    status_label = Label(text="Status:", font_size=12, bold=True, spacing_above="small")
    status_dropdown = DropDown(
      items=[
        ('Select Status', None),
        ('✅ Good', 'good'),
        ('⚠️ Needs Attention', 'needs_attention'),
        ('🚨 Urgent', 'urgent')
      ],
      spacing_above="small"
    )

    # Notes textbox
    notes_label = Label(text="Notes (optional):", font_size=12, bold=True, spacing_above="small")
    notes_box = TextArea(
      placeholder="Add notes...",
      height=80,
      spacing_above="small"
    )

    # Photo upload
    photo_label = Label(text="Photo (optional):", font_size=12, bold=True, spacing_above="small")
    photo_upload = FileLoader(
      text="📷 Upload Photo",
      spacing_above="small"
    )

    # Store template reference
    status_dropdown.tag = template
    notes_box.tag = template
    photo_upload.tag = template

    # Restore previous values AND show photo preview if resuming
    template_id = template.get_id()
    if template_id in self.all_responses:
      saved = self.all_responses[template_id]
      status_dropdown.selected_value = saved.get('status')
      notes_box.text = saved.get('notes', '')

      # Show photo preview if exists
      if saved.get('photo'):
        photo_preview = Label(
          text="📎 Photo previously attached",
          foreground="#16a34a",
          font_size=12,
          bold=True,
          spacing_above="small"
        )
        item_panel.add_component(description)
        item_panel.add_component(photo_preview)  # Add preview before status
        item_panel.add_component(status_label)
        item_panel.add_component(status_dropdown)
        item_panel.add_component(notes_label)
        item_panel.add_component(notes_box)
        item_panel.add_component(photo_label)
        item_panel.add_component(photo_upload)
        return item_panel

    # Add components to panel (normal flow without photo preview)
    item_panel.add_component(description)
    item_panel.add_component(status_label)
    item_panel.add_component(status_dropdown)
    item_panel.add_component(notes_label)
    item_panel.add_component(notes_box)
    item_panel.add_component(photo_label)
    item_panel.add_component(photo_upload)

    return item_panel

  def save_current_page(self):
    """Save responses from current page before navigating"""
    for component in self.checklist_panel.get_components():
      if isinstance(component, ColumnPanel) and hasattr(component, 'role') and component.role == "checklist-item":
        # Find the dropdown, notes, and photo
        status_dropdown = None
        notes_box = None
        photo_upload = None

        for item in component.get_components():
          if isinstance(item, DropDown) and hasattr(item, 'tag'):
            status_dropdown = item
          elif isinstance(item, TextArea) and hasattr(item, 'tag'):
            notes_box = item
          elif isinstance(item, FileLoader) and hasattr(item, 'tag'):
            photo_upload = item

        # Save response
        if status_dropdown and status_dropdown.tag:
          template = status_dropdown.tag
          template_id = template.get_id()

          self.all_responses[template_id] = {
            'template': template,
            'status': status_dropdown.selected_value,
            'notes': notes_box.text if notes_box else '',
            'photo': photo_upload.file if photo_upload and photo_upload.file else None
          }

  @handle("submit_button", "click")
  def submit_button_click(self, **event_args):
    """Handle next page or final submit"""
    # Save current page responses
    self.save_current_page()

    # Check if we're on the last page
    if self.current_page < len(self.categories_list) - 1:
      # Go to next page
      self.current_page += 1
      self.show_page()
    else:
      # Final submit - save all responses to database
      self.save_inspection()

  def save_inspection(self):
    """Save all inspection items without duplicates"""
    saved_count = 0

    # Create a list of items to process (don't iterate dict directly to avoid RuntimeError)
    items_to_save = list(self.all_responses.items())
    
    for template_id, response in items_to_save:
      if response['status']:  # Only save if status was selected
        
        # Check if item already exists (from incomplete inspection resume)
        existing = app_tables.inspection_items.get(
          inspection=self.inspection,
          template_item=response['template']
        )
        
        if existing:
          # UPDATE existing item instead of creating duplicate
          existing['status'] = response['status']
          existing['notes'] = response['notes'] or ""
          existing['photo'] = response['photo']
        else:
          # Create new item
          app_tables.inspection_items.add_row(
            inspection=self.inspection,
            template_item=response['template'],
            status=response['status'],
            notes=response['notes'] or "",
            photo=response['photo']
          )
        
        saved_count += 1

    # Mark inspection as complete
    self.inspection['completed'] = True

    # Complete assignment if provided
    if self.assignment:
      try:
        anvil.server.call('mark_assignment_completed', self.assignment)
        print(f"✅ Assignment completed for {self.inspection['facility']['name']}")
      except Exception as e:
        print(f"Error completing assignment: {e}")

    # Show confirmation
    alert(f"Inspection completed! {saved_count} items recorded.")

    # Go back to start form
    open_form('StartInspectionForm')

  @handle("back_button", "click")
  def back_button_click(self, **event_args):
    """Go to previous page"""
    # Save current page first
    self.save_current_page()

    # Go back
    if self.current_page > 0:
      self.current_page -= 1
      self.show_page()

  @handle("home_button", "click")
  def home_button_click(self, **event_args):
    """Go to home - saves progress automatically"""
    if confirm("Exit inspection? Your progress has been saved. You can resume later from the home screen."):
      # Progress is already saved in inspection_items table
      # Just go home - don't delete
      open_form('HomeForm')

  @handle("cancel_button", "click")
  def cancel_button_click(self, **event_args):
    """Cancel inspection and delete all progress"""
    if confirm("Are you sure you want to cancel this inspection? All progress will be lost."):
      # Delete all items
      for item in app_tables.inspection_items.search(inspection=self.inspection):
        item.delete()
      
      # Delete the incomplete inspection record
      self.inspection.delete()

      # Go back to start inspection form
      open_form('StartInspectionForm')