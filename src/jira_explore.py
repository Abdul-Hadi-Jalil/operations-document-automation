import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta
import json
import os

# ============================================
# CONFIGURATION - Fill in your details here
# ============================================
JIRA_URL = os.getenv('')  # Replace with your Jira URL
EMAIL = "youruser@example.com"                # Replace with your email
API_TOKEN = "your-api-token"                    # Replace with your API token

# ============================================
# EXPLORATION FUNCTIONS
# ============================================

def print_section(title):
    """Helper to print section headers"""
    print("\n" + "="*80)
    print(f" {title}")
    print("="*80)

def fetch_json(url):
    """Helper to fetch and parse JSON from Jira API"""
    try:
        response = requests.get(url, auth=HTTPBasicAuth(EMAIL, API_TOKEN))
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Error {response.status_code}: {response.text[:200]}")
            return None
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return None

def explore_projects():
    """1. Show all available projects"""
    print_section("📁 1. ALL AVAILABLE PROJECTS")
    
    url = f"{JIRA_URL}/rest/api/3/project"
    projects = fetch_json(url)
    
    if projects:
        print(f"Found {len(projects)} projects:\n")
        for project in projects:
            print(f"  📌 Project Key: {project['key']}")
            print(f"     Name: {project['name']}")
            print(f"     ID: {project['id']}")
            print(f"     Type: {project.get('projectTypeKey', 'N/A')}")
            print()
    return projects

def explore_recent_tickets(project_key=None, days=7):
    """2. Show recent tickets (last N days)"""
    print_section(f"📋 2. RECENT TICKETS (Last {days} days)")
    
    # Calculate date range
    today = datetime.now().strftime('%Y-%m-%d')
    since_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Build JQL query
    jql = f"created >= '{since_date}' AND created <= '{today}'"
    if project_key:
        jql = f"project = {project_key} AND {jql}"
    
    jql += " ORDER BY created DESC"
    
    url = f"{JIRA_URL}/rest/api/3/search"
    params = {
        'jql': jql,
        'maxResults': 10,  # Limit to 10 most recent
        'fields': ['summary', 'created', 'status', 'issuetype', 'project']
    }
    
    response = requests.get(url, params=params, auth=HTTPBasicAuth(EMAIL, API_TOKEN))
    
    if response.status_code == 200:
        data = response.json()
        total = data['total']
        print(f"Found {total} tickets in the last {days} days\n")
        
        for issue in data['issues']:
            key = issue['key']
            fields = issue['fields']
            print(f"  🎫 {key}")
            print(f"     Summary: {fields['summary']}")
            print(f"     Created: {fields['created']}")
            print(f"     Status: {fields['status']['name']}")
            print(f"     Type: {fields['issuetype']['name']}")
            print()
        
        if total > 10:
            print(f"  ... and {total - 10} more tickets")
    else:
        print(f"❌ Failed to fetch tickets: {response.status_code}")
        print(response.text[:300])

def explore_today_tickets(project_key=None):
    """3. Show today's tickets"""
    print_section(f"📅 3. TODAY'S TICKETS")
    
    today = datetime.now().strftime('%Y-%m-%d')
    
    jql = f"created >= '{today}'"
    if project_key:
        jql = f"project = {project_key} AND {jql}"
    jql += " ORDER BY created DESC"
    
    url = f"{JIRA_URL}/rest/api/3/search"
    params = {
        'jql': jql,
        'maxResults': 20,
        'fields': ['summary', 'created', 'status', 'issuetype', 'description', 'labels']
    }
    
    response = requests.get(url, params=params, auth=HTTPBasicAuth(EMAIL, API_TOKEN))
    
    if response.status_code == 200:
        data = response.json()
        print(f"Found {data['total']} tickets created today\n")
        
        for issue in data['issues']:
            key = issue['key']
            fields = issue['fields']
            print(f"  🎫 {key}")
            print(f"     Summary: {fields['summary']}")
            print(f"     Type: {fields['issuetype']['name']}")
            print(f"     Status: {fields['status']['name']}")
            print(f"     Labels: {fields.get('labels', [])}")
            
            # Show first 200 chars of description
            desc = fields.get('description', '')
            if desc:
                # Handle different description formats
                if isinstance(desc, dict):
                    # Atlassian Document Format
                    desc_text = extract_text_from_adf(desc)
                else:
                    desc_text = str(desc)
                print(f"     Description preview: {desc_text[:200]}...")
            print()

def extract_text_from_adf(adf_doc):
    """Extract plain text from Atlassian Document Format"""
    text_parts = []
    
    def recurse_content(content_list):
        for item in content_list:
            if 'text' in item:
                text_parts.append(item['text'])
            if 'content' in item:
                recurse_content(item['content'])
    
    if 'content' in adf_doc:
        recurse_content(adf_doc['content'])
    
    return ' '.join(text_parts)

def explore_single_ticket(issue_key):
    """4. Deep dive into a single ticket - shows EVERYTHING"""
    print_section(f"🔍 4. DEEP DIVE: {issue_key}")
    
    # Get all fields
    url = f"{JIRA_URL}/rest/api/3/issue/{issue_key}"
    response = requests.get(url, auth=HTTPBasicAuth(EMAIL, API_TOKEN))
    
    if response.status_code == 200:
        issue = response.json()
        fields = issue['fields']
        
        # Basic info
        print(f"\n📌 BASIC INFORMATION:")
        print(f"  Key: {issue['key']}")
        print(f"  ID: {issue['id']}")
        print(f"  Summary: {fields['summary']}")
        print(f"  Issue Type: {fields['issuetype']['name']}")
        print(f"  Status: {fields['status']['name']}")
        print(f"  Created: {fields['created']}")
        print(f"  Updated: {fields['updated']}")
        
        # People
        print(f"\n👥 PEOPLE:")
        if fields.get('assignee'):
            print(f"  Assignee: {fields['assignee']['displayName']}")
        if fields.get('reporter'):
            print(f"  Reporter: {fields['reporter']['displayName']}")
        
        # Description
        print(f"\n📝 DESCRIPTION:")
        desc = fields.get('description', '')
        if desc and isinstance(desc, dict):
            desc_text = extract_text_from_adf(desc)
            print(f"  {desc_text[:500]}")
        else:
            print(f"  {str(desc)[:500]}")
        
        # Labels and Components
        print(f"\n🏷️  LABELS: {fields.get('labels', [])}")
        print(f"🔧 COMPONENTS: {[c['name'] for c in fields.get('components', [])]}")
        
        # Custom Fields - MOST IMPORTANT FOR YOUR USE CASE
        print(f"\n🔧 CUSTOM FIELDS (with values):")
        print("-" * 60)
        
        custom_fields_found = False
        for field_id, value in fields.items():
            if 'customfield' in field_id and value is not None:
                custom_fields_found = True
                # Get field name
                field_url = f"{JIRA_URL}/rest/api/3/field/{field_id}"
                field_response = requests.get(field_url, auth=HTTPBasicAuth(EMAIL, API_TOKEN))
                if field_response.status_code == 200:
                    field_name = field_response.json().get('name', 'Unknown')
                else:
                    field_name = 'Unknown'
                
                print(f"\n  Field ID: {field_id}")
                print(f"  Field Name: {field_name}")
                print(f"  Value: {value}")
        
        if not custom_fields_found:
            print("  No custom fields found with values")
        
        # All field names (even empty ones)
        print(f"\n📋 ALL FIELD NAMES (including empty):")
        print("-" * 60)
        field_count = 0
        for field_id, value in fields.items():
            if 'customfield' in field_id:
                field_count += 1
                field_url = f"{JIRA_URL}/rest/api/3/field/{field_id}"
                field_response = requests.get(field_url, auth=HTTPBasicAuth(EMAIL, API_TOKEN))
                if field_response.status_code == 200:
                    field_name = field_response.json().get('name', 'Unknown')
                    print(f"  {field_id}: {field_name}")

def explore_jql_possibilities():
    """5. Show what you can search for"""
    print_section("🔎 5. JQL SEARCH POSSIBILITIES")
    
    print("""
    Here are examples of JQL queries you can use to find tickets:
    
    📅 DATE-BASED:
      • created >= "2024-01-15"                    # Created on or after date
      • created = "2024-01-15"                     # Created exactly on date
      • updated >= "-1d"                           # Updated in last day
      • created >= startOfDay()                    # Created today
      
    📝 TEXT-BASED:
      • summary ~ "business"                        # Summary contains "business"
      • description ~ "business ID"                 # Description contains "business ID"
      • summary ~ "14769"                          # Summary contains number
      • text ~ "Company"                        # Any text field contains
      
    🏷️ LABELS:
      • labels = "business-export"                 # Exact label match
      • labels in ("export", "staff")              # Multiple labels
      
    🔧 CUSTOM FIELDS:
      • cf[10042] ~ "14769"                        # Custom field contains
      • "Business ID" = "14769"                    # Named custom field
      
    🎯 COMBINING:
      • project = WAL AND created >= startOfDay()
      • project = WAL AND summary ~ "business" AND created >= "-7d"
    """)

# ============================================
# MAIN EXPLORATION
# ============================================

def main():
    print_section("🚀 JIRA EXPLORATION TOOL")
    print("This script will help you discover where business information is stored")
    
    # 1. Show all projects
    projects = explore_projects()
    
    # 2. Ask which project to explore
    print_section("❓ SELECT PROJECT")
    if projects:
        print("Available project keys:")
        for p in projects:
            print(f"  • {p['key']} - {p['name']}")
        
        project_key = input("\nEnter project key to explore (or press Enter to skip): ").strip().upper()
        if not project_key:
            project_key = None
    else:
        project_key = None
    
    # 3. Show today's tickets
    explore_today_tickets(project_key)
    
    # 4. Show recent tickets (last 7 days)
    explore_recent_tickets(project_key, days=7)
    
    # 5. Offer to deep dive into a specific ticket
    print_section("🔍 DEEP DIVE OPTION")
    ticket_key = input("Enter a ticket key to examine in detail (or press Enter to skip): ").strip().upper()
    if ticket_key:
        explore_single_ticket(ticket_key)
    
    # 6. Show JQL possibilities
    explore_jql_possibilities()
    
    # 7. Summary
    print_section("✅ EXPLORATION COMPLETE")
    print("""
    NEXT STEPS:
    1. Look at the custom fields above - find one that contains business ID/name
    2. Note the field name (e.g., "Business ID", "Client Name", etc.)
    3. Check if business info is in summary, labels, or description
    4. Once identified, we can automate extraction from today's tickets
    
    Common places to find business information:
    • Custom fields (most likely)
    • Summary/title (e.g., "Update Business #14769 - ...")
    • Labels (e.g., "business-14769")
    • Description text
    """)

if __name__ == "__main__":
    main()