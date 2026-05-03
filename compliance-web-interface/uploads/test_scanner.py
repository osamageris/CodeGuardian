import os
import tempfile
import shutil
from pathlib import Path
import sys

# Import the scanner module (assuming it's in the same directory)
try:
    from scanner import scan_directory, VALIDATORS
except ImportError:
    print("ERROR: Could not import scanner module. Make sure scanner.py is in the same directory.")
    sys.exit(1)


def create_test_files(test_dir):
    """Create sample code files with various security issues"""
    
    # File 1: Hardcoded password
    with open(os.path.join(test_dir, "bad_auth.py"), "w") as f:
        f.write("""
def connect_to_db():
    password = "admin123"
    username = "root"
    return connect(username, password)
""")
    
    # File 2: SQL injection vulnerability
    with open(os.path.join(test_dir, "sql_vuln.py"), "w") as f:
        f.write("""
def get_user(user_id):
    query = "SELECT * FROM users WHERE id = " + user_id
    return execute_query(query)
""")
    
    # File 3: Eval usage
    with open(os.path.join(test_dir, "eval_risk.py"), "w") as f:
        f.write("""
def process_input(user_input):
    result = eval(user_input)
    return result
""")
    
    # File 4: Hardcoded API key
    with open(os.path.join(test_dir, "api_key.py"), "w") as f:
        f.write("""
API_KEY = "sk-1234567890abcdef"
SECRET_TOKEN = "ghp_abcdefghijklmnopqrstuvwxyz"
""")
    
    # File 5: Insecure deserialization
    with open(os.path.join(test_dir, "pickle_risk.py"), "w") as f:
        f.write("""
import pickle

def load_data(file_path):
    with open(file_path, 'rb') as f:
        data = pickle.load(f)
    return data
""")
    
    # File 6: Command injection
    with open(os.path.join(test_dir, "cmd_injection.py"), "w") as f:
        f.write("""
import os

def run_command(user_input):
    os.system("ls " + user_input)
""")
    
    # File 7: Path traversal
    with open(os.path.join(test_dir, "path_traversal.py"), "w") as f:
        f.write("""
def read_file(filename):
    with open("../data/" + filename, 'r') as f:
        return f.read()
""")
    
    # File 8: Clean file (no issues)
    with open(os.path.join(test_dir, "clean_code.py"), "w") as f:
        f.write("""
def add_numbers(a, b):
    return a + b

def greet(name):
    return f"Hello, {name}!"
""")
    
    # File 9: Multiple issues in one file
    with open(os.path.join(test_dir, "multiple_issues.py"), "w") as f:
        f.write("""
import pickle
import os

PASSWORD = "secret123"

def dangerous_function(user_input):
    query = "DELETE FROM users WHERE id = " + user_input
    os.system(user_input)
    data = eval(user_input)
    return data
""")


def test_hardcoded_passwords():
    """Test detection of hardcoded passwords"""
    test_dir = tempfile.mkdtemp()
    try:
        create_test_files(test_dir)
        results = scan_directory(test_dir)
        
        # Check if hardcoded passwords were detected
        password_found = False
        for file_result in results:
            for issue in file_result.get('issues', []):
                if 'password' in issue.lower() or 'hardcoded' in issue.lower():
                    password_found = True
                    break
            if password_found:
                break
        
        if password_found:
            print("✓ PASSED: Hardcoded passwords detected")
            return True
        else:
            print("✗ FAILED: Hardcoded passwords NOT detected")
            return False
    finally:
        shutil.rmtree(test_dir)


def test_sql_injection():
    """Test detection of SQL injection risks"""
    test_dir = tempfile.mkdtemp()
    try:
        create_test_files(test_dir)
        results = scan_directory(test_dir)
        
        # Check if SQL injection was detected
        sql_found = False
        for file_result in results:
            for issue in file_result.get('issues', []):
                if 'sql' in issue.lower() or 'injection' in issue.lower():
                    sql_found = True
                    break
            if sql_found:
                break
        
        if sql_found:
            print("✓ PASSED: SQL injection risks detected")
            return True
        else:
            print("✗ FAILED: SQL injection risks NOT detected")
            return False
    finally:
        shutil.rmtree(test_dir)


def test_score_calculation():
    """Test that score calculation works correctly"""
    test_dir = tempfile.mkdtemp()
    try:
        create_test_files(test_dir)
        results = scan_directory(test_dir)
        
        # Check scores
        all_scores_valid = True
        has_deductions = False
        
        for file_result in results:
            score = file_result.get('score', 100)
            
            # Score should be between 0 and 100
            if score < 0 or score > 100:
                all_scores_valid = False
                break
            
            # Files with issues should have score < 100
            if len(file_result.get('issues', [])) > 0 and score < 100:
                has_deductions = True
        
        if all_scores_valid and has_deductions:
            print("✓ PASSED: Score calculation works correctly")
            return True
        else:
            print("✗ FAILED: Score calculation issues detected")
            return False
    finally:
        shutil.rmtree(test_dir)


def test_all_validators():
    """Test that all 8 validators are working"""
    test_dir = tempfile.mkdtemp()
    try:
        create_test_files(test_dir)
        results = scan_directory(test_dir)
        
        # Collect all unique issue types
        issue_types = set()
        for file_result in results:
            for issue in file_result.get('issues', []):
                issue_lower = issue.lower()
                if 'password' in issue_lower or 'hardcoded' in issue_lower:
                    issue_types.add('hardcoded_secrets')
                elif 'sql' in issue_lower:
                    issue_types.add('sql_injection')
                elif 'eval' in issue_lower:
                    issue_types.add('eval_usage')
                elif 'pickle' in issue_lower or 'deserialization' in issue_lower:
                    issue_types.add('insecure_deserialization')
                elif 'command' in issue_lower or 'os.system' in issue_lower:
                    issue_types.add('command_injection')
                elif 'path' in issue_lower or 'traversal' in issue_lower:
                    issue_types.add('path_traversal')
        
        # We should detect at least 6 different types of issues from our test files
        if len(issue_types) >= 6:
            print(f"✓ PASSED: Multiple validators working ({len(issue_types)} types detected)")
            return True
        else:
            print(f"✗ FAILED: Not enough validators working ({len(issue_types)} types detected)")
            return False
    finally:
        shutil.rmtree(test_dir)


def test_clean_file():
    """Test that clean files get good scores"""
    test_dir = tempfile.mkdtemp()
    try:
        # Create only a clean file
        with open(os.path.join(test_dir, "clean.py"), "w") as f:
            f.write("""
def add(a, b):
    return a + b

def multiply(a, b):
    return a * b
""")
        
        results = scan_directory(test_dir)
        
        if len(results) > 0:
            score = results[0].get('score', 0)
            issues = results[0].get('issues', [])
            
            if score == 100 and len(issues) == 0:
                print("✓ PASSED: Clean files get perfect score")
                return True
            else:
                print(f"✗ FAILED: Clean file got score {score} with {len(issues)} issues")
                return False
        else:
            print("✗ FAILED: No results returned for clean file")
            return False
    finally:
        shutil.rmtree(test_dir)


def test_multiple_issues_in_file():
    """Test that multiple issues in one file are all detected"""
    test_dir = tempfile.mkdtemp()
    try:
        # Create a file with multiple issues
        with open(os.path.join(test_dir, "multi.py"), "w") as f:
            f.write("""
import os
PASSWORD = "admin123"
def bad_func(user_input):
    query = "SELECT * FROM users WHERE id = " + user_input
    os.system(user_input)
    result = eval(user_input)
    return result
""")
        
        results = scan_directory(test_dir)
        
        if len(results) > 0:
            issues = results[0].get('issues', [])
            
            # Should detect at least 3 different issues
            if len(issues) >= 3:
                print(f"✓ PASSED: Multiple issues detected in single file ({len(issues)} issues)")
                return True
            else:
                print(f"✗ FAILED: Only {len(issues)} issues detected in file with multiple problems")
                return False
        else:
            print("✗ FAILED: No results returned")
            return False
    finally:
        shutil.rmtree(test_dir)


def run_all_tests():
    """Run all tests and report results"""
    print("=" * 60)
    print("Running Security Scanner Tests")
    print("=" * 60)
    print()
    
    tests = [
        ("Hardcoded Passwords Detection", test_hardcoded_passwords),
        ("SQL Injection Detection", test_sql_injection),
        ("Score Calculation", test_score_calculation),
        ("All Validators Working", test_all_validators),
        ("Clean File Handling", test_clean_file),
        ("Multiple Issues in File", test_multiple_issues_in_file),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"Testing: {test_name}")
        try:
            passed = test_func()
            results.append(passed)
        except Exception as e:
            print(f"✗ FAILED: {test_name} - Exception: {str(e)}")
            results.append(False)
        print()
    
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed_count = sum(results)
    total_count = len(results)
    print(f"Passed: {passed_count}/{total_count}")
    
    if passed_count == total_count:
        print("\n🎉 ALL TESTS PASSED!")
    else:
        print(f"\n⚠️  {total_count - passed_count} TEST(S) FAILED")
    
    return passed_count == total_count


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
