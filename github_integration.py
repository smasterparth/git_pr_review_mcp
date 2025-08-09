import os
import requests # This library/module is used to send authenticated HTTP requests to the GitHub API, fetching both general PR metadata and detailed file-level changes.
import traceback
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')

def fetch_pr_changes(repo_owner: str, repo_name: str, pr_number: int) -> list:
    """fetch_pr_changes() function retrieves and returns changes from a given GitHub pull request. 
            It takes three parameters, namely repo_owner, repo_name, and pr_number, and it returns a 
            structured list of file changes along with PR metadata.

    Args:
        repo_owner (str): Owner of the repository.
        repo_name (str): Name of the repository.
        pr_number (int): Pull Request number.

    Returns:
        list: List of changed files in the Pull Request.
    """ 

    print(f"Fetching changes for PR #{pr_number} in {repo_owner}/{repo_name}...")

    pr_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/pulls/{pr_number}"
    files_url = f"{pr_url}/files"
    headers = {'Authorization': f'token {GITHUB_TOKEN}'}

    try:
        # Get git PR metadata 
        pr_response = requests.get(pr_url, headers=headers)
        pr_response.raise_for_status()   # need to check meaning of this code line
        pr_data = pr_response.json()

        # Get file changes
        files_response = requests.get(files_url, headers=headers)
        files_response.raise_for_status() # need to check meaning of this code line
        files_data = files_response.json()

        # Combining PR metadata and file changes
        changes = []
        for file in files_data:
            change = {
                'filename': file['filename'],
                'status': file['status'],      # 'added', 'modified', or 'removed'
                'additions': file['additions'],
                'deletions': file['deletions'],
                'changes': file['changes'],
                'patch': file.get('patch', ''),  # the actual diff content
                'raw_url': file.get('raw_url', ''),  # URL to the raw file content
                'content_url': file.get('contents_url', ''),  # URL to the file content
            }
            changes.append(change)

        # Add PR metadata to the changes
        pr_info = {
            'title': pr_data['title'],
            'description': pr_data['body'],
            'author': pr_data['user']['login'],
            'created_at': pr_data['created_at'],
            'updated_at': pr_data['updated_at'],
            'state': pr_data['state'],
            'total_changes': len(changes),
            'changes': changes
        }

        print(f"Successfully fetched {len(changes)} changes")

        return pr_info


    except Exception as e:
        print(f"Error fetching PR changes: {str(e)}")
        traceback.print_exc()
        return None
    
# Example usage for debugging
# pr_data = fetch_pr_changes('owner', 'repo', 1)
# print(pr_data)
