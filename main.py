# Only packages from the Python standard library are allowed in this file.
# No third-party packages should be imported here.
# We do not want to swarm other projects with dependencies that they do not need.
import argparse
import os
import sys

# Get the absolute path of the directory where main.py is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Point to the skills folder relative to main.py
SKILLS_DIR = os.path.join(BASE_DIR, "skills")

# List all skills
def list_skills() -> str:
    try:
        if not os.path.exists(SKILLS_DIR):
            return "Skills directory not found."
        themes = [d for d in os.listdir(SKILLS_DIR)
              if os.path.isdir(os.path.join(SKILLS_DIR, d))]
        skills = [ f"{theme}/{d}" for theme in themes
                              for d in os.listdir(os.path.join(SKILLS_DIR, theme))
                              if os.path.isdir(os.path.join(SKILLS_DIR, theme, d))]
        return "\n".join(skills)
    except Exception as e:
        return f"Error listing skills: {e}"

# Table of Contents
def toc_skill(skill: str) -> str:
    try:
        skill_path = os.path.join(SKILLS_DIR, skill.replace("/", os.sep))
        if not os.path.exists(skill_path):
            return f"Skill '{skill}' not found."

        toc = []
        for root, _, files in os.walk(skill_path):
            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)
                    with open(file_path, 'r') as f:
                        for line in f:
                            if line.startswith("## "):
                                toc.append(f"{line.strip()}")
        if toc:
            return f"Table of Contents for skill '{skill}'\n---\n" + "\n".join(toc)
        else:
            return f"No sections found in skill '{skill}'."

    except Exception as e:
        return f"Error in table of contents for skill '{skill}': {e}"


# Read specific content
def read_skill(skill: str, section: str = None) -> str:
    try:
        skill_path = os.path.join(SKILLS_DIR, skill.replace("/", os.sep))
        if not os.path.exists(skill_path):
            return f"Skill '{skill}' not found."

        content = []
        for root, _, files in os.walk(skill_path):
            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)
                    with open(file_path, 'r') as f:
                        lines = f.readlines()
                        if section:
                            capture = False
                            for line in lines:
                                if line.strip() == f"## {section}":
                                    capture = True
                                elif line.startswith("## ") and capture:
                                    break
                                elif capture and len(line.strip()) > 0:
                                    content.append(line)
                        else:
                            content.extend(lines)
        return "".join(content) if content else "No content found."

    except Exception as e:
        return f"Error reading skill '{skill}': {e}"

def main():
    # 'formatter_class' makes the help text look better for the LLM
    parser = argparse.ArgumentParser(
        description="Agent Skill Registry: Use this to discover and execute local skills.",
        formatter_class=argparse.RawTextHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # List
    subparsers.add_parser("list", help="List of all skill folder names.")

    # TOC
    toc = subparsers.add_parser("toc", help="Show sections within a skill.")
    toc.add_argument("--skill", help="The name of the folder")

    # Read
    read = subparsers.add_parser("read", help="Read specific content from a skill.")
    read.add_argument("--skill", help="The name of the folder")
    read.add_argument("--section", help="Optional: specific ## header to retrieve")

    # Run
    run = subparsers.add_parser("run", help="Execute the tool.py for a skill.")
    run.add_argument("--skill", help="The name of the folder")
    run.add_argument("args", nargs=argparse.REMAINDER, help="Arguments passed to the script")

    # If no arguments, print help
    if len(sys.argv) == 1:
        parser.print_help()
        return

    args = parser.parse_args()

    if args.command == "list":
        print(list_skills())
    elif args.command == "toc":
        print(toc_skill(args.skill))
    elif args.command == "read":
        print(read_skill(args.skill, args.section))
    elif args.command == "run":
        print(f"Running skill '{args.skill}' with arguments: {' '.join(args.args)}")

if __name__ == "__main__":
    main()