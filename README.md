# Warehouse Management System
A Python web application for managing warehouse stock, sales, purchases, 
and account balance — built iteratively from a CLI script to a Flask web app.

# Project evolution
This project was developed in iteratively with each stage focusing on improving 
the structure, usability and being applicable to real world:
 
- Initial CLI-based warehouse system
- Added persistent storage using JSON
- Refactored into an object-oriented design using Manager class 
- Introduced decorators for cleaner command handling and autosaving
- Migrated to a web interface using Flask, Jinja2 templating, HTML and CSS

Earlier development stages are available in a separate repository: 
https://github.com/urszula-mucha/Eng12_Urszula_Mucha/blob/main/Lesson3_Collections/homework_company_operations.py

# Tech stack
- **Backend:** Python, Flask
- **Templating:** Jinja2
- **Frontend:** HTML, Spectre.css, custom CSS
- **Storage:** JSON files

# Front-end approach
For the user interface I chose the Spectre.css framework instead of writing 
all the styles from scratch. This decision was intentional and based on 2 key considerations:

### Efficiency!
Leveraging well-designed, existing tools is more effective than rebuilding the whole 
system from scratch - leaves more time for rethinking logic and architecture.
### Integration skills
This project demonstrates the ability integrate external CSS frameworks via CDN within the <head> element.

# Design philosophy
- Clean architecture over complexity.
- Separation of concerns: routing in main.py, business logic in actions.py, file management in file_repository.py
- Practical decisions over reinventing already-solved problems.