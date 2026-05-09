import os
from dotenv import load_dotenv
from database.db_manager import create_tables
from ui.app import DAiryApp

def main():
    load_dotenv()
    
    create_tables()
    
    app = DAiryApp()
    app.mainloop()

if __name__ == "__main__":
    main()
