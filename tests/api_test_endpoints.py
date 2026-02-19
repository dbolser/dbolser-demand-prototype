import requests
import json
import os
import argparse
from dotenv import load_dotenv

load_dotenv()

def get_base_url_and_headers(env):
    if env == "local":
        base_url = "http://localhost:7071/api"
        headers = {"Content-Type": "application/json"}
    elif env == "func":
        auth_key = os.environ.get("AZURE_FUNCTION_KEY")
        if not auth_key:
            raise ValueError("AZURE_FUNCTION_KEY not found in environment variables for 'main' environment.")
        base_url = os.environ.get("AZURE_FUNCTION_URL")
        headers = {"Content-Type": "application/json", "x-functions-key": auth_key}
    elif env == "trial":
        auth_key = os.environ.get("USER_KEY")
        if not auth_key:
            raise ValueError("USER_KEY not found in environment variables")
        base_url = os.environ.get("PUBLIC_API_URL")
        headers = {"Content-Type": "application/json", "Ocp-Apim-Subscription-Key": auth_key}
    
    else:
        raise ValueError(f"Unknown environment: {env}. Use 'local' or 'main'.")
    return base_url, headers

# Shared data between tests
shared_data = {}

def print_test_result(test_name, response):
    """Helper function to print test results."""
    print(f"--- {test_name} ---")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {response.json()}")
    except json.JSONDecodeError:
        print(f"Response: {response.text}")
    print("-" * (len(test_name) + 8))
    print()

# Global variables for BASE_URL and headers, set after argument parsing
BASE_URL = ""
headers = {}

def test_01_create_org():
    """Test 01: Create New Organization"""
    url = f"{BASE_URL}/org"
    response = requests.post(url, headers=headers)
    print_test_result("Test 01: Create New Organization", response)
    assert response.status_code == 201
    org_uuid = response.json().get("org_uuid")
    assert org_uuid
    shared_data["org_uuid"] = org_uuid

def test_02_create_portfolio():
    """Test 02: Create New Portfolio"""
    url = f"{BASE_URL}/portfolio"
    payload = {"org_uuid": shared_data["org_uuid"]}
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 02: Create New Portfolio", response)
    assert response.status_code == 201
    portfolio_uuid = response.json().get("portfolio_uuid")
    assert portfolio_uuid
    shared_data["portfolio_uuid"] = portfolio_uuid

def test_03_add_records():
    """Test 03: Add Records to Portfolio"""
    url = f"{BASE_URL}/records"
    payload = {
        "portfolio_uuid": shared_data["portfolio_uuid"],
        "org_uuid": shared_data["org_uuid"],
        "records": [
            {
                "title": "Test Record 1",
                "summary": "This is a test summary.",
                "record_metadata": {"author": "Test Author"}
            }
        ]
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 03: Add Records to Portfolio", response)
    assert response.status_code == 201
    record_uuids = response.json().get("record_uuids")
    assert record_uuids and len(record_uuids) == 1
    shared_data["record_uuids"] = record_uuids

def test_04_get_portfolio_records_A():
    """Test 04: Get Portfolio Records"""
    url = f"{BASE_URL}/portfolio-records"
    payload = {
        "portfolio_uuid": "05e5a5cb-72db-4929-ab3c-3bd46bb47129",
        "org_uuid": "94c97924-f612-43e2-92fe-59f5d87d4d58"
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 04: Get Portfolio Records - A", response)
    assert response.status_code == 200
    records = response.json().get("records")

def test_04_get_portfolio_records_B():
    """Test 04: Get Portfolio Records"""
    url = f"{BASE_URL}/portfolio-records"
    payload = {
        "portfolio_uuid": "3b63de57-e5f1-4185-a533-9e4f4388b5df",
        "org_uuid": "ad79b8cf-96ee-4f3c-b264-3919c5541d72"
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 04: Get Portfolio Records - B", response)
    assert response.status_code == 200
    records = response.json().get("records")

def test_05_get_demand_sources():
    """Test 05: Get Demand Sources"""
    url = f"{BASE_URL}/demand-sources"
    response = requests.get(url,headers=headers)
    print_test_result("Test 05: Get Demand Sources", response)
    assert response.status_code == 200
    sources = response.json().get("sources")
    assert sources
    shared_data["demand_source_uuid"] = sources[0]['uuid']


def test_06_analyze_portfolio():
    """Test 06: Analyze Portfolio"""
    url = f"{BASE_URL}/analyze"
    payload = {
        "portfolio_uuid": shared_data["portfolio_uuid"],
        "org_uuid": shared_data["org_uuid"],
        "sources": ['efc9689c-b321-400a-bf7a-361f73e718df']
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 06: Analyze Portfolio", response)
    assert response.status_code == 200
    analysis_uuid = response.json().get("analysis_uuid")
    assert analysis_uuid
    shared_data["analysis_uuid"] = analysis_uuid

def test_07_get_portfolio_scores_A():
    """Test 07: Get Portfolio Scores - A"""
    url = f"{BASE_URL}/scores"
    payload = {
        "org_uuid": "94c97924-f612-43e2-92fe-59f5d87d4d58",
        "analysis_uuid": "f8e6c61e-aaa2-44bc-b11f-048a22c71df8"
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 07: Get Portfolio Scores", response)
    assert response.status_code == 200
    assert "analysis_results" in response.json()

def test_07_get_portfolio_scores_B():
    """Test 07: Get Portfolio Scores - B"""
    url = f"{BASE_URL}/scores"
    payload = {
        "org_uuid": "ad79b8cf-96ee-4f3c-b264-3919c5541d72",
        "analysis_uuid": '333f40dd-6f9b-42d7-a463-287c6eed7a2e'
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 07: Get Portfolio Scores", response)
    assert response.status_code == 200
    assert "analysis_results" in response.json()

def test_08_get_report_types():
    """Test 08: Get Report Types"""
    url = f"{BASE_URL}/report-types"
    response = requests.get(url,headers=headers)
    print_test_result("Test 08: Get Report Types", response)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    shared_data["report_type"] = response.json()[0]

def test_09_generate_report():
    """Test 09: Generate Report"""
    url = f"{BASE_URL}/report"
    payload = {
        "org_uuid": shared_data["org_uuid"],
        "analysis_uuid": shared_data["analysis_uuid"],
        "report_type": "Executive"
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 09: Generate Report", response)
    assert response.status_code == 201
    report_uuid = response.json().get("report_uuid")
    assert report_uuid
    shared_data["report_uuid"] = report_uuid

def test_10_fetch_report_A():
    """Test 10: Fetch Report - A"""
    url = f"{BASE_URL}/fetch-report"
    payload = {
        "org_uuid": "94c97924-f612-43e2-92fe-59f5d87d4d58",
        "report_uuid": "cf5799f7-43ca-40f5-ae13-81982f8afafd"
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 10: Fetch Report - A", response)
    assert response.status_code == 200
    assert "report" in response.json()

def test_10_fetch_report_B():
    """Test 10: Fetch Report - B"""
    url = f"{BASE_URL}/fetch-report"
    payload = {
        "org_uuid": "ad79b8cf-96ee-4f3c-b264-3919c5541d72",
        "report_uuid": "21b2d7a9-80ec-4555-beae-96804ad0f5bd"
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 10: Fetch Report - B", response)
    assert response.status_code == 200
    assert "report" in response.json()

def test_11_error_wrong_org_uuid_for_analysis():
    """Test 11: Error - Wrong org_uuid for /api/scores (analysis)"""
    url = f"{BASE_URL}/scores"
    payload = {
        "org_uuid": "00000000-0000-0000-0000-000000000000",  # Wrong/fake org_uuid
        "analysis_uuid": shared_data.get("analysis_uuid", "f8e6c61e-aaa2-44bc-b11f-048a22c71df8")
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 11: Error - Wrong org_uuid for Analysis", response)
    assert response.status_code in [400, 401, 403, 404], f"Expected error status, got {response.status_code}"
    print("✓ Test passed: Wrong org_uuid correctly rejected\n")

def test_12_error_wrong_org_uuid_for_portfolio():
    """Test 12: Error - Wrong org_uuid for /api/portfolio-records"""
    url = f"{BASE_URL}/portfolio-records"
    payload = {
        "portfolio_uuid": shared_data.get("portfolio_uuid", "05e5a5cb-72db-4929-ab3c-3bd46bb47129"),
        "org_uuid": "00000000-0000-0000-0000-000000000000"  # Wrong/fake org_uuid
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 12: Error - Wrong org_uuid for Portfolio", response)
    assert response.status_code in [400, 401, 403, 404], f"Expected error status, got {response.status_code}"
    print("✓ Test passed: Wrong org_uuid correctly rejected\n")

def test_13_error_wrong_org_uuid_for_report():
    """Test 13: Error - Wrong org_uuid for /api/fetch-report"""
    url = f"{BASE_URL}/fetch-report"
    payload = {
        "org_uuid": "00000000-0000-0000-0000-000000000000",  # Wrong/fake org_uuid
        "report_uuid": shared_data.get("report_uuid", "cf5799f7-43ca-40f5-ae13-81982f8afafd")
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 13: Error - Wrong org_uuid for Report", response)
    assert response.status_code in [400, 401, 403, 404], f"Expected error status, got {response.status_code}"
    print("✓ Test passed: Wrong org_uuid correctly rejected\n")

def test_14_error_incomplete_analysis():
    """Test 14: Error - Fetch incomplete/non-existent analysis"""
    url = f"{BASE_URL}/scores"
    payload = {
        "org_uuid": shared_data.get("org_uuid"),
        "analysis_uuid": "99999999-9999-9999-9999-999999999999"  # Non-existent analysis
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 14: Error - Incomplete/Non-existent Analysis", response)
    # Should return error for non-existent analysis or indicate it's not ready
    assert response.status_code in [404, 400, 202, 425], f"Expected error/pending status, got {response.status_code}"
    print("✓ Test passed: Incomplete analysis correctly handled\n")

def test_14b_error_analysis_in_progress():
    """Test 14b: Error - Fetch analysis that is initialized but not complete"""
    # Step 1: Trigger a new analysis
    analyze_url = f"{BASE_URL}/analyze"
    analyze_payload = {
        "portfolio_uuid": shared_data.get("portfolio_uuid"),
        "org_uuid": shared_data.get("org_uuid"),
        "sources": ['efc9689c-b321-400a-bf7a-361f73e718df']
    }
    analyze_response = requests.post(analyze_url, data=json.dumps(analyze_payload), headers=headers)
    print_test_result("Test 14b: Trigger New Analysis", analyze_response)

    if analyze_response.status_code != 200:
        print(f"⚠ Warning: Analysis creation failed with status {analyze_response.status_code}")
        return

    new_analysis_uuid = analyze_response.json().get("analysis_uuid")
    assert new_analysis_uuid, "No analysis_uuid returned from /analyze"
    print(f"Created analysis: {new_analysis_uuid}")

    # Step 2: Immediately try to fetch scores (should not be ready yet)
    scores_url = f"{BASE_URL}/scores"
    scores_payload = {
        "org_uuid": shared_data.get("org_uuid"),
        "analysis_uuid": new_analysis_uuid
    }
    scores_response = requests.post(scores_url, data=json.dumps(scores_payload), headers=headers)
    print_test_result("Test 14b: Fetch In-Progress Analysis Scores", scores_response)

    # Should return pending/processing status or error indicating analysis not complete
    # Common status codes: 202 (Accepted/Processing), 425 (Too Early), 404 (Not Ready), 400 (Bad Request with message)
    assert scores_response.status_code in [202, 425, 404, 400, 503], \
        f"Expected in-progress/pending status, got {scores_response.status_code}"

    # Check if response indicates the analysis is not complete
    response_data = scores_response.json() if scores_response.headers.get('content-type', '').startswith('application/json') else {}
    if 'status' in response_data:
        print(f"Analysis status: {response_data.get('status')}")
    if 'message' in response_data:
        print(f"Message: {response_data.get('message')}")

    print("✓ Test passed: In-progress analysis correctly identified as not complete\n")

    # Store the new analysis UUID in case we want to check it later
    shared_data["incomplete_analysis_uuid"] = new_analysis_uuid

def test_15_error_incomplete_report():
    """Test 15: Error - Fetch incomplete/non-existent report"""
    url = f"{BASE_URL}/fetch-report"
    payload = {
        "org_uuid": shared_data.get("org_uuid"),
        "report_uuid": "99999999-9999-9999-9999-999999999999"  # Non-existent report
    }
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print_test_result("Test 15: Error - Incomplete/Non-existent Report", response)
    # Should return error for non-existent report or indicate it's not ready
    assert response.status_code in [404, 400, 202, 425], f"Expected error/pending status, got {response.status_code}"
    print("✓ Test passed: Incomplete report correctly handled\n")

def test_16_create_analysis_and_fetch_scores():
    """Test 16: Create New Analysis and Fetch Scores (with polling)"""
    import time
    
    # Step 1: Create a new analysis
    analyze_url = f"{BASE_URL}/analyze"
    analyze_payload = {
        "portfolio_uuid": shared_data.get("portfolio_uuid"),
        "org_uuid": shared_data.get("org_uuid"),
        "sources": ['efc9689c-b321-400a-bf7a-361f73e718df']
    }
    analyze_response = requests.post(analyze_url, data=json.dumps(analyze_payload), headers=headers)
    print_test_result("Test 16a: Create New Analysis", analyze_response)
    
    assert analyze_response.status_code == 200, f"Expected 200, got {analyze_response.status_code}"
    analysis_uuid = analyze_response.json().get("analysis_uuid")
    assert analysis_uuid, "No analysis_uuid returned from /analyze"
    print(f"✓ Analysis created: {analysis_uuid}\n")
    
    # Step 2: Poll for analysis completion (with timeout)
    scores_url = f"{BASE_URL}/scores"
    scores_payload = {
        "org_uuid": shared_data.get("org_uuid"),
        "analysis_uuid": analysis_uuid
    }
    
    max_retries = 30  # 30 retries
    retry_delay = 2   # 2 seconds between retries
    analysis_complete = False
    
    print(f"Polling for analysis completion (max {max_retries * retry_delay} seconds)...")
    
    for attempt in range(max_retries):
        time.sleep(retry_delay)
        scores_response = requests.post(scores_url, data=json.dumps(scores_payload), headers=headers)
        
        if scores_response.status_code == 200:
            # Analysis might be complete
            response_data = scores_response.json()
            status = response_data.get("status", "")
            
            if status == "complete":
                print(f"✓ Analysis completed after ~{(attempt + 1) * retry_delay} seconds")
                print_test_result("Test 16b: Fetch Completed Scores", scores_response)
                
                # Verify analysis results structure
                assert "analysis_results" in response_data, "Missing analysis_results in response"
                analysis_results = response_data["analysis_results"]
                assert isinstance(analysis_results, list), "analysis_results should be a list"
                
                if len(analysis_results) > 0:
                    # Verify result structure
                    first_result = analysis_results[0]
                    assert "uuid" in first_result, "Missing uuid in analysis result"
                    assert "title" in first_result, "Missing title in analysis result"
                    assert "summary" in first_result, "Missing summary in analysis result"
                    assert "references" in first_result, "Missing references in analysis result"
                    assert "scores" in first_result, "Missing scores in analysis result"
                    
                    print(f"✓ Found {len(analysis_results)} result(s) with proper structure")
                    print(f"✓ First result has {len(first_result['references'])} reference(s)")
                
                analysis_complete = True
                break
            elif status == "failed":
                error_msg = response_data.get("error", "Unknown error")
                print(f"✗ Analysis failed: {error_msg}")
                assert False, f"Analysis failed: {error_msg}"
            else:
                print(f"  Attempt {attempt + 1}/{max_retries}: Status is '{status}', retrying...")
        elif scores_response.status_code == 404:
            # Analysis not ready or error message
            response_data = scores_response.json() if scores_response.headers.get('content-type', '').startswith('application/json') else {}
            error = response_data.get("error", "Unknown error")
            if "not ready" in error.lower() or "initialized" in error.lower():
                print(f"  Attempt {attempt + 1}/{max_retries}: Analysis not ready, retrying...")
            else:
                print(f"✗ Unexpected error: {error}")
                assert False, f"Unexpected error: {error}"
        else:
            print(f"  Attempt {attempt + 1}/{max_retries}: Status {scores_response.status_code}, retrying...")
    
    assert analysis_complete, f"Analysis did not complete within {max_retries * retry_delay} seconds"
    print("✓ Test passed: Analysis created and scores fetched successfully\n")
    
    # Store for potential future tests
    shared_data["completed_analysis_uuid"] = analysis_uuid


if __name__ == "__main__":

    
    parser = argparse.ArgumentParser(description="Run API tests against local or main environment.")
    parser.add_argument("--env", type=str, default="local", choices=["local", "func",'trial'],
                        help="Specify the environment to test against: 'local', 'func or  'trial'.")
    args = parser.parse_args()

    BASE_URL, headers = get_base_url_and_headers(args.env)

    test_01_create_org()
    test_02_create_portfolio()
    test_03_add_records()
    test_04_get_portfolio_records_A()
    test_04_get_portfolio_records_B()
    test_05_get_demand_sources()
    test_06_analyze_portfolio()
    test_07_get_portfolio_scores_A()
    test_07_get_portfolio_scores_B()
    test_08_get_report_types()
    test_09_generate_report()
    test_10_fetch_report_A()
    test_10_fetch_report_B()

    # Error handling tests
    print("\n" + "="*50)
    print("Running Error Handling Tests")
    print("="*50 + "\n")
    test_11_error_wrong_org_uuid_for_analysis()
    test_12_error_wrong_org_uuid_for_portfolio()
    test_13_error_wrong_org_uuid_for_report()
    test_14_error_incomplete_analysis()
    test_14b_error_analysis_in_progress()
    test_15_error_incomplete_report()

    # Integration test - Create analysis and fetch scores
    print("\n" + "="*50)
    print("Running Integration Tests")
    print("="*50 + "\n")
    test_16_create_analysis_and_fetch_scores()

    print("All tests passed!")

