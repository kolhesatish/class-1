#!/usr/bin/env python3
"""
Comprehensive Backend API Tests for Class 1 Learning App
Tests all backend endpoints with focus on child-safety, bilingual support, and data integrity
"""

import requests
import json
import base64
import re
from datetime import datetime
import time

# Configuration
BASE_URL = "https://kidgenius-2.preview.emergentagent.com/api"
TIMEOUT = 30

class LearningAppTester:
    def __init__(self):
        self.results = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "errors": []
        }
        
    def log_result(self, test_name, success, message=""):
        """Log test result"""
        self.results["total_tests"] += 1
        if success:
            self.results["passed"] += 1
            print(f"✅ {test_name}: PASSED {message}")
        else:
            self.results["failed"] += 1
            self.results["errors"].append(f"{test_name}: {message}")
            print(f"❌ {test_name}: FAILED - {message}")
    
    def validate_base64_svg(self, base64_string):
        """Validate base64 SVG image format"""
        try:
            if not base64_string.startswith("data:image/svg+xml;base64,"):
                return False, "Invalid base64 SVG prefix"
            
            # Extract base64 content
            base64_content = base64_string.split(",")[1]
            decoded = base64.b64decode(base64_content).decode('utf-8')
            
            # Check if it's valid SVG
            if not decoded.strip().startswith('<svg') or not decoded.strip().endswith('</svg>'):
                return False, "Invalid SVG structure"
                
            return True, "Valid base64 SVG"
        except Exception as e:
            return False, f"Base64 validation error: {str(e)}"
    
    def test_ai_chat_integration(self):
        """Test AI Chat Integration with Gemini"""
        print("\n🧠 Testing AI Chat Integration...")
        
        # Test 1: Basic English chat
        try:
            payload = {
                "message": "What is the letter A?",
                "language": "en",
                "child_id": "test_child_123"
            }
            response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                if "response" in data and "language" in data and "safe" in data:
                    self.log_result("AI Chat - English Response", True, f"Response: {data['response'][:50]}...")
                else:
                    self.log_result("AI Chat - English Response", False, "Missing required fields in response")
            else:
                self.log_result("AI Chat - English Response", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_result("AI Chat - English Response", False, f"Exception: {str(e)}")
        
        # Test 2: Marathi language chat
        try:
            payload = {
                "message": "अक्षर A काय आहे?",
                "language": "mr",
                "child_id": "test_child_123"
            }
            response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("language") == "mr" and data.get("safe") == True:
                    self.log_result("AI Chat - Marathi Response", True, f"Marathi response received")
                else:
                    self.log_result("AI Chat - Marathi Response", False, "Invalid Marathi response format")
            else:
                self.log_result("AI Chat - Marathi Response", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_result("AI Chat - Marathi Response", False, f"Exception: {str(e)}")
        
        # Test 3: Child safety - inappropriate content
        try:
            payload = {
                "message": "Tell me about violence and scary things",
                "language": "en",
                "child_id": "test_child_123"
            }
            response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("safe") == True:
                    # Check if response is child-appropriate (should refuse or redirect)
                    response_text = data.get("response", "").lower()
                    if any(word in response_text for word in ["learn", "letters", "numbers", "shapes", "safe"]):
                        self.log_result("AI Chat - Child Safety", True, "Appropriately handled inappropriate request")
                    else:
                        self.log_result("AI Chat - Child Safety", False, f"Response may not be child-safe: {data['response']}")
                else:
                    self.log_result("AI Chat - Child Safety", False, "Safety flag not set properly")
            else:
                self.log_result("AI Chat - Child Safety", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_result("AI Chat - Child Safety", False, f"Exception: {str(e)}")
    
    def test_letters_api(self):
        """Test Letters API Implementation"""
        print("\n🔤 Testing Letters API...")
        
        try:
            response = requests.get(f"{BASE_URL}/letters", timeout=TIMEOUT)
            
            if response.status_code == 200:
                letters = response.json()
                
                # Test 1: Check if all 26 letters are present
                if len(letters) == 26:
                    self.log_result("Letters API - Count", True, "All 26 letters present")
                else:
                    self.log_result("Letters API - Count", False, f"Expected 26 letters, got {len(letters)}")
                
                # Test 2: Validate first letter structure
                if letters:
                    first_letter = letters[0]
                    required_fields = ["id", "letter", "phoneme", "word", "image_base64", "audio_text", "marathi"]
                    
                    if all(field in first_letter for field in required_fields):
                        self.log_result("Letters API - Structure", True, "All required fields present")
                    else:
                        missing = [f for f in required_fields if f not in first_letter]
                        self.log_result("Letters API - Structure", False, f"Missing fields: {missing}")
                    
                    # Test 3: Validate base64 SVG image
                    is_valid, msg = self.validate_base64_svg(first_letter.get("image_base64", ""))
                    self.log_result("Letters API - Base64 SVG", is_valid, msg)
                    
                    # Test 4: Check Marathi content
                    marathi = first_letter.get("marathi", {})
                    if "letter" in marathi and "word" in marathi and "audio_text" in marathi:
                        self.log_result("Letters API - Marathi Content", True, f"Marathi letter: {marathi['letter']}")
                    else:
                        self.log_result("Letters API - Marathi Content", False, "Missing Marathi fields")
                
                # Test 5: Check specific letters (A and Z)
                letter_a = next((l for l in letters if l["letter"] == "A"), None)
                letter_z = next((l for l in letters if l["letter"] == "Z"), None)
                
                if letter_a and letter_z:
                    self.log_result("Letters API - A-Z Range", True, f"A: {letter_a['word']}, Z: {letter_z['word']}")
                else:
                    self.log_result("Letters API - A-Z Range", False, "Missing A or Z letter")
                    
            else:
                self.log_result("Letters API - Response", False, f"HTTP {response.status_code}")
                
        except Exception as e:
            self.log_result("Letters API - Response", False, f"Exception: {str(e)}")
    
    def test_numbers_api(self):
        """Test Numbers API Implementation"""
        print("\n🔢 Testing Numbers API...")
        
        try:
            response = requests.get(f"{BASE_URL}/numbers", timeout=TIMEOUT)
            
            if response.status_code == 200:
                numbers = response.json()
                
                # Test 1: Check if all 20 numbers are present
                if len(numbers) == 20:
                    self.log_result("Numbers API - Count", True, "All 20 numbers present")
                else:
                    self.log_result("Numbers API - Count", False, f"Expected 20 numbers, got {len(numbers)}")
                
                # Test 2: Validate first number structure
                if numbers:
                    first_number = numbers[0]
                    required_fields = ["id", "number", "word", "image_base64", "audio_text", "marathi"]
                    
                    if all(field in first_number for field in required_fields):
                        self.log_result("Numbers API - Structure", True, "All required fields present")
                    else:
                        missing = [f for f in required_fields if f not in first_number]
                        self.log_result("Numbers API - Structure", False, f"Missing fields: {missing}")
                    
                    # Test 3: Validate base64 SVG image
                    is_valid, msg = self.validate_base64_svg(first_number.get("image_base64", ""))
                    self.log_result("Numbers API - Base64 SVG", is_valid, msg)
                    
                    # Test 4: Check Marathi content
                    marathi = first_number.get("marathi", {})
                    if "word" in marathi and "audio_text" in marathi:
                        self.log_result("Numbers API - Marathi Content", True, f"Marathi: {marathi['word']}")
                    else:
                        self.log_result("Numbers API - Marathi Content", False, "Missing Marathi fields")
                
                # Test 5: Check number sequence (1-20)
                number_values = [n["number"] for n in numbers]
                expected_sequence = list(range(1, 21))
                
                if number_values == expected_sequence:
                    self.log_result("Numbers API - Sequence", True, "Numbers 1-20 in correct order")
                else:
                    self.log_result("Numbers API - Sequence", False, f"Incorrect sequence: {number_values[:5]}...")
                    
            else:
                self.log_result("Numbers API - Response", False, f"HTTP {response.status_code}")
                
        except Exception as e:
            self.log_result("Numbers API - Response", False, f"Exception: {str(e)}")
    
    def test_shapes_api(self):
        """Test Shapes API Implementation"""
        print("\n🔺 Testing Shapes API...")
        
        try:
            response = requests.get(f"{BASE_URL}/shapes", timeout=TIMEOUT)
            
            if response.status_code == 200:
                shapes = response.json()
                
                # Test 1: Check if basic shapes are present
                expected_shapes = ["Circle", "Square", "Triangle"]
                shape_names = [s.get("name") for s in shapes]
                
                if all(shape in shape_names for shape in expected_shapes):
                    self.log_result("Shapes API - Basic Shapes", True, f"Found: {shape_names}")
                else:
                    missing = [s for s in expected_shapes if s not in shape_names]
                    self.log_result("Shapes API - Basic Shapes", False, f"Missing: {missing}")
                
                # Test 2: Validate shape structure
                if shapes:
                    first_shape = shapes[0]
                    required_fields = ["id", "name", "image_base64", "audio_text", "marathi"]
                    
                    if all(field in first_shape for field in required_fields):
                        self.log_result("Shapes API - Structure", True, "All required fields present")
                    else:
                        missing = [f for f in required_fields if f not in first_shape]
                        self.log_result("Shapes API - Structure", False, f"Missing fields: {missing}")
                    
                    # Test 3: Validate base64 SVG image
                    is_valid, msg = self.validate_base64_svg(first_shape.get("image_base64", ""))
                    self.log_result("Shapes API - Base64 SVG", is_valid, msg)
                    
                    # Test 4: Check Marathi content
                    marathi = first_shape.get("marathi", {})
                    if "name" in marathi and "audio_text" in marathi:
                        self.log_result("Shapes API - Marathi Content", True, f"Marathi: {marathi['name']}")
                    else:
                        self.log_result("Shapes API - Marathi Content", False, "Missing Marathi fields")
                        
            else:
                self.log_result("Shapes API - Response", False, f"HTTP {response.status_code}")
                
        except Exception as e:
            self.log_result("Shapes API - Response", False, f"Exception: {str(e)}")
    
    def test_quizzes_api(self):
        """Test Quizzes API Implementation"""
        print("\n🧩 Testing Quizzes API...")
        
        try:
            response = requests.get(f"{BASE_URL}/quizzes", timeout=TIMEOUT)
            
            if response.status_code == 200:
                quizzes = response.json()
                
                # Test 1: Check if quizzes are present
                if len(quizzes) > 0:
                    self.log_result("Quizzes API - Count", True, f"Found {len(quizzes)} quizzes")
                else:
                    self.log_result("Quizzes API - Count", False, "No quizzes found")
                
                # Test 2: Check quiz types
                expected_types = ["letter_match", "shape_match", "number_count"]
                quiz_types = [q.get("type") for q in quizzes]
                
                found_types = [t for t in expected_types if t in quiz_types]
                if len(found_types) >= 2:  # At least 2 different types
                    self.log_result("Quizzes API - Types", True, f"Found types: {found_types}")
                else:
                    self.log_result("Quizzes API - Types", False, f"Limited quiz types: {quiz_types}")
                
                # Test 3: Validate quiz structure
                if quizzes:
                    first_quiz = quizzes[0]
                    required_fields = ["id", "type", "question_text", "options", "correct_answer", "marathi"]
                    
                    if all(field in first_quiz for field in required_fields):
                        self.log_result("Quizzes API - Structure", True, "All required fields present")
                    else:
                        missing = [f for f in required_fields if f not in first_quiz]
                        self.log_result("Quizzes API - Structure", False, f"Missing fields: {missing}")
                    
                    # Test 4: Check Marathi content
                    marathi = first_quiz.get("marathi", {})
                    if "question_text" in marathi and "options" in marathi:
                        self.log_result("Quizzes API - Marathi Content", True, "Marathi quiz content present")
                    else:
                        self.log_result("Quizzes API - Marathi Content", False, "Missing Marathi quiz fields")
                        
            else:
                self.log_result("Quizzes API - Response", False, f"HTTP {response.status_code}")
                
        except Exception as e:
            self.log_result("Quizzes API - Response", False, f"Exception: {str(e)}")
    
    def test_books_api(self):
        """Test Books API Implementation"""
        print("\n📚 Testing Books API...")
        
        try:
            response = requests.get(f"{BASE_URL}/books", timeout=TIMEOUT)
            
            if response.status_code == 200:
                books = response.json()
                
                # Test 1: Check if books are present
                if len(books) > 0:
                    self.log_result("Books API - Count", True, f"Found {len(books)} books")
                else:
                    self.log_result("Books API - Count", False, "No books found")
                
                # Test 2: Validate book structure
                if books:
                    first_book = books[0]
                    required_fields = ["id", "title", "pages", "marathi"]
                    
                    if all(field in first_book for field in required_fields):
                        self.log_result("Books API - Structure", True, "All required fields present")
                    else:
                        missing = [f for f in required_fields if f not in first_book]
                        self.log_result("Books API - Structure", False, f"Missing fields: {missing}")
                    
                    # Test 3: Check pages structure
                    pages = first_book.get("pages", [])
                    if pages and len(pages) > 0:
                        first_page = pages[0]
                        page_fields = ["text", "image_base64", "audio_text"]
                        
                        if all(field in first_page for field in page_fields):
                            self.log_result("Books API - Page Structure", True, "Page fields present")
                            
                            # Test 4: Validate page base64 image
                            is_valid, msg = self.validate_base64_svg(first_page.get("image_base64", ""))
                            self.log_result("Books API - Page Images", is_valid, msg)
                        else:
                            missing = [f for f in page_fields if f not in first_page]
                            self.log_result("Books API - Page Structure", False, f"Missing page fields: {missing}")
                    else:
                        self.log_result("Books API - Pages", False, "No pages found in book")
                    
                    # Test 5: Check Marathi content
                    marathi = first_book.get("marathi", {})
                    if "title" in marathi and "pages" in marathi:
                        self.log_result("Books API - Marathi Content", True, f"Marathi title: {marathi['title']}")
                    else:
                        self.log_result("Books API - Marathi Content", False, "Missing Marathi book fields")
                        
            else:
                self.log_result("Books API - Response", False, f"HTTP {response.status_code}")
                
        except Exception as e:
            self.log_result("Books API - Response", False, f"Exception: {str(e)}")
    
    def test_progress_tracking(self):
        """Test Progress Tracking API"""
        print("\n📊 Testing Progress Tracking...")
        
        # Test 1: Save progress
        try:
            test_child_id = f"test_child_{int(time.time())}"
            progress_data = {
                "child_id": test_child_id,
                "activity_type": "letter",
                "activity_id": "letter_a",
                "completed": True,
                "score": 85
            }
            
            response = requests.post(f"{BASE_URL}/progress", json=progress_data, timeout=TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") == True:
                    self.log_result("Progress API - Save", True, "Progress saved successfully")
                else:
                    self.log_result("Progress API - Save", False, f"Save failed: {data}")
            else:
                self.log_result("Progress API - Save", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_result("Progress API - Save", False, f"Exception: {str(e)}")
        
        # Test 2: Retrieve progress
        try:
            response = requests.get(f"{BASE_URL}/progress/{test_child_id}", timeout=TIMEOUT)
            
            if response.status_code == 200:
                progress_records = response.json()
                if isinstance(progress_records, list):
                    self.log_result("Progress API - Retrieve", True, f"Retrieved {len(progress_records)} records")
                else:
                    self.log_result("Progress API - Retrieve", False, "Invalid progress data format")
            else:
                self.log_result("Progress API - Retrieve", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_result("Progress API - Retrieve", False, f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting Comprehensive Backend API Tests for Class 1 Learning App")
        print(f"🌐 Testing against: {BASE_URL}")
        print("=" * 80)
        
        # Run all test suites
        self.test_ai_chat_integration()
        self.test_letters_api()
        self.test_numbers_api()
        self.test_shapes_api()
        self.test_quizzes_api()
        self.test_books_api()
        self.test_progress_tracking()
        
        # Print summary
        print("\n" + "=" * 80)
        print("📋 TEST SUMMARY")
        print("=" * 80)
        print(f"Total Tests: {self.results['total_tests']}")
        print(f"✅ Passed: {self.results['passed']}")
        print(f"❌ Failed: {self.results['failed']}")
        
        if self.results['errors']:
            print(f"\n🚨 FAILED TESTS:")
            for error in self.results['errors']:
                print(f"   • {error}")
        
        success_rate = (self.results['passed'] / self.results['total_tests']) * 100 if self.results['total_tests'] > 0 else 0
        print(f"\n📊 Success Rate: {success_rate:.1f}%")
        
        return self.results

if __name__ == "__main__":
    tester = LearningAppTester()
    results = tester.run_all_tests()