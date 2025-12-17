
import requests
from bs4 import BeautifulSoup
import json
import re

def scrape_umamusu_skills():
    url = "https://umamusu.wiki/Game:List_of_Skills"
    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}")
        return

    soup = BeautifulSoup(response.content, "html.parser")
    
    all_skills = []
    
    # helper to find the next table for a header
    def find_next_table(start_node):
        # mw-headline is usually inside a span inside h2/h3
        header_tag = start_node.find_parent(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        if not header_tag:
            header_tag = start_node # Fallback if it is the tag itself

        curr = header_tag.next_sibling
        while curr:
            if curr.name == 'table':
                return curr
            if curr.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                return None # Found another header before table
            curr = curr.next_sibling
        return None

    headlines = soup.find_all(class_="mw-headline")
    
    for headline in headlines:
        skill_info = headline.text.strip()
        # Find associated table
        table = find_next_table(headline)
        
        if not table:
            continue
            
        # Analyze headers to find column indices
        headers = [th.text.strip() for th in table.find_all('tr')[0].find_all('th')]
        
        try:
            name_idx = -1
            desc_idx = -1
            skill_pts_idx = -1
            eval_pts_idx = -1
            ratio_idx = -1
            
            # Flexible matching for headers
            for i, h in enumerate(headers):
                h_lower = h.lower()
                if "skill name" in h_lower:
                    name_idx = i
                elif "description" in h_lower:
                    desc_idx = i
                elif "skill points" in h_lower:
                    skill_pts_idx = i
                elif "eval. points" in h_lower:
                    eval_pts_idx = i
                elif "point ratio" in h_lower:
                    ratio_idx = i
            
            if name_idx == -1 or desc_idx == -1:
                # heuristic: Name is usually 1, Desc 2
                if len(headers) >= 3:
                    name_idx = 1
                    desc_idx = 2
                else: 
                    continue # Not a skill table
        except Exception:
            continue

        rows = table.find_all('tr')[1:] # Skip header
        
        for row in rows:
            cols = row.find_all(['td', 'th'])
            if len(cols) <= max(name_idx, desc_idx):
                continue
                
            name_cell = cols[name_idx]
            desc_cell = cols[desc_idx]
            
            # Check for JP tag in name
            # <sup>JP</sup> check
            if name_cell.find('sup', string='JP') or "JP" in [s.text for s in name_cell.find_all('sup')]:
                continue
            
            skill_name = name_cell.get_text(strip=True)
            description = desc_cell.get_text(strip=True)
            
            skill_obj = {
                "Skill-Info": skill_info,
                "Skill Name": skill_name,
                "Description": description
            }
            
            if skill_pts_idx != -1 and len(cols) > skill_pts_idx:
                skill_obj["Skill Points"] = cols[skill_pts_idx].get_text(strip=True)
            
            if eval_pts_idx != -1 and len(cols) > eval_pts_idx:
                skill_obj["Eval. Points"] = cols[eval_pts_idx].get_text(strip=True)
                
            if ratio_idx != -1 and len(cols) > ratio_idx:
                skill_obj["Point Ratio"] = cols[ratio_idx].get_text(strip=True)
            
            # Extract type from description: (Value)
            # "Ist in der description ein Wert in Klammern"
            type_match = re.search(r'\((.*?)\)', description)
            if type_match:
                skill_obj["type"] = type_match.group(1)
                
            all_skills.append(skill_obj)

    output_file = "scraped_skills.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_skills, f, ensure_ascii=False, indent=4)
    
    print(f"Successfully scraped {len(all_skills)} skills to {output_file}")

if __name__ == "__main__":
    scrape_umamusu_skills()
