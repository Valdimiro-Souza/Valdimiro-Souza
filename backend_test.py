#!/usr/bin/env python3
"""
Backend Test Suite for RAC Management System
Tests all API endpoints systematically with realistic data
"""

import requests
import json
from datetime import datetime, timedelta
import uuid
import sys

# Backend URL from frontend .env
BASE_URL = "https://24a90f14-303e-4b48-a712-61d5ba81056e.preview.emergentagent.com/api"

class RACTestSuite:
    def __init__(self):
        self.session = requests.Session()
        self.created_colaboradores = []
        self.created_racs = []
        self.test_results = {
            'dashboard': {'passed': 0, 'failed': 0, 'errors': []},
            'colaboradores': {'passed': 0, 'failed': 0, 'errors': []},
            'racs': {'passed': 0, 'failed': 0, 'errors': []},
            'models': {'passed': 0, 'failed': 0, 'errors': []}
        }

    def log_result(self, category, test_name, success, error_msg=None):
        """Log test results"""
        if success:
            self.test_results[category]['passed'] += 1
            print(f"✅ {test_name}")
        else:
            self.test_results[category]['failed'] += 1
            self.test_results[category]['errors'].append(f"{test_name}: {error_msg}")
            print(f"❌ {test_name}: {error_msg}")

    def test_colaboradores_crud(self):
        """Test all Colaboradores CRUD operations"""
        print("\n=== TESTING COLABORADORES CRUD ===")
        
        # Test 1: Create Colaborador
        try:
            colaborador_data = {
                "nome": "João Silva Santos",
                "cargo": "Técnico de Segurança",
                "setor": "Operações Industriais"
            }
            
            response = self.session.post(f"{BASE_URL}/colaboradores", json=colaborador_data)
            
            if response.status_code == 200:
                colaborador = response.json()
                # Verify UUID format
                if 'id' in colaborador and len(colaborador['id']) == 36:
                    self.created_colaboradores.append(colaborador['id'])
                    self.log_result('colaboradores', 'POST /colaboradores - Create', True)
                    self.log_result('models', 'UUID format validation', True)
                else:
                    self.log_result('colaboradores', 'POST /colaboradores - Create', False, "Invalid UUID format")
                    self.log_result('models', 'UUID format validation', False, "ID not in UUID format")
            else:
                self.log_result('colaboradores', 'POST /colaboradores - Create', False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result('colaboradores', 'POST /colaboradores - Create', False, str(e))

        # Test 2: Create second colaborador for more comprehensive testing
        try:
            colaborador_data2 = {
                "nome": "Maria Oliveira Costa",
                "cargo": "Supervisora de Produção",
                "setor": "Manufatura"
            }
            
            response = self.session.post(f"{BASE_URL}/colaboradores", json=colaborador_data2)
            
            if response.status_code == 200:
                colaborador = response.json()
                self.created_colaboradores.append(colaborador['id'])
                self.log_result('colaboradores', 'POST /colaboradores - Create second', True)
            else:
                self.log_result('colaboradores', 'POST /colaboradores - Create second', False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result('colaboradores', 'POST /colaboradores - Create second', False, str(e))

        # Test 3: List all Colaboradores
        try:
            response = self.session.get(f"{BASE_URL}/colaboradores")
            
            if response.status_code == 200:
                colaboradores = response.json()
                if isinstance(colaboradores, list) and len(colaboradores) >= len(self.created_colaboradores):
                    self.log_result('colaboradores', 'GET /colaboradores - List all', True)
                else:
                    self.log_result('colaboradores', 'GET /colaboradores - List all', False, f"Expected list with at least {len(self.created_colaboradores)} items")
            else:
                self.log_result('colaboradores', 'GET /colaboradores - List all', False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result('colaboradores', 'GET /colaboradores - List all', False, str(e))

        # Test 4: Get specific Colaborador
        if self.created_colaboradores:
            try:
                colaborador_id = self.created_colaboradores[0]
                response = self.session.get(f"{BASE_URL}/colaboradores/{colaborador_id}")
                
                if response.status_code == 200:
                    colaborador = response.json()
                    if colaborador.get('id') == colaborador_id:
                        self.log_result('colaboradores', 'GET /colaboradores/{id} - Get specific', True)
                    else:
                        self.log_result('colaboradores', 'GET /colaboradores/{id} - Get specific', False, "ID mismatch")
                else:
                    self.log_result('colaboradores', 'GET /colaboradores/{id} - Get specific', False, f"Status: {response.status_code}")
                    
            except Exception as e:
                self.log_result('colaboradores', 'GET /colaboradores/{id} - Get specific', False, str(e))

        # Test 5: Get non-existent Colaborador (should return 404)
        try:
            fake_id = str(uuid.uuid4())
            response = self.session.get(f"{BASE_URL}/colaboradores/{fake_id}")
            
            if response.status_code == 404:
                self.log_result('colaboradores', 'GET /colaboradores/{id} - Not found (404)', True)
            else:
                self.log_result('colaboradores', 'GET /colaboradores/{id} - Not found (404)', False, f"Expected 404, got {response.status_code}")
                
        except Exception as e:
            self.log_result('colaboradores', 'GET /colaboradores/{id} - Not found (404)', False, str(e))

    def test_racs_crud(self):
        """Test all RACs CRUD operations"""
        print("\n=== TESTING RACS CRUD ===")
        
        if not self.created_colaboradores:
            self.log_result('racs', 'RACs CRUD Tests', False, "No colaboradores available for testing")
            return

        colaborador_id = self.created_colaboradores[0]
        
        # Test 1: Create RAC with future date (should be 'valido')
        try:
            future_date = (datetime.utcnow() + timedelta(days=60)).isoformat()
            rac_data = {
                "colaborador_id": colaborador_id,
                "categoria": "RAC 01",
                "tipo": "Trabalho em Altura",
                "codigo": "NR-35",
                "data_vencimento": future_date,
                "observacoes": "Treinamento obrigatório para trabalhos acima de 2 metros"
            }
            
            response = self.session.post(f"{BASE_URL}/racs", json=rac_data)
            
            if response.status_code == 200:
                rac = response.json()
                if rac.get('status') == 'valido' and 'id' in rac:
                    self.created_racs.append(rac['id'])
                    self.log_result('racs', 'POST /racs - Create valid RAC', True)
                    self.log_result('racs', 'Status calculation - Valid', True)
                else:
                    self.log_result('racs', 'POST /racs - Create valid RAC', False, f"Status: {rac.get('status')}")
            else:
                self.log_result('racs', 'POST /racs - Create valid RAC', False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result('racs', 'POST /racs - Create valid RAC', False, str(e))

        # Test 2: Create RAC with near expiry date (should be 'vencendo')
        try:
            near_date = (datetime.utcnow() + timedelta(days=15)).isoformat()
            rac_data = {
                "colaborador_id": colaborador_id,
                "categoria": "RAC 02",
                "tipo": "Espaço Confinado",
                "codigo": "NR-33",
                "data_vencimento": near_date,
                "observacoes": "Renovação necessária em breve"
            }
            
            response = self.session.post(f"{BASE_URL}/racs", json=rac_data)
            
            if response.status_code == 200:
                rac = response.json()
                if rac.get('status') == 'vencendo':
                    self.created_racs.append(rac['id'])
                    self.log_result('racs', 'POST /racs - Create expiring RAC', True)
                    self.log_result('racs', 'Status calculation - Expiring', True)
                else:
                    self.log_result('racs', 'POST /racs - Create expiring RAC', False, f"Status: {rac.get('status')}")
            else:
                self.log_result('racs', 'POST /racs - Create expiring RAC', False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result('racs', 'POST /racs - Create expiring RAC', False, str(e))

        # Test 3: Create RAC with past date (should be 'vencido')
        try:
            past_date = (datetime.utcnow() - timedelta(days=10)).isoformat()
            rac_data = {
                "colaborador_id": colaborador_id,
                "categoria": "RAC 03",
                "tipo": "Soldagem",
                "codigo": "PRO-SOL-001",
                "data_vencimento": past_date,
                "observacoes": "Treinamento vencido - necessária renovação urgente"
            }
            
            response = self.session.post(f"{BASE_URL}/racs", json=rac_data)
            
            if response.status_code == 200:
                rac = response.json()
                if rac.get('status') == 'vencido':
                    self.created_racs.append(rac['id'])
                    self.log_result('racs', 'POST /racs - Create expired RAC', True)
                    self.log_result('racs', 'Status calculation - Expired', True)
                else:
                    self.log_result('racs', 'POST /racs - Create expired RAC', False, f"Status: {rac.get('status')}")
            else:
                self.log_result('racs', 'POST /racs - Create expired RAC', False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result('racs', 'POST /racs - Create expired RAC', False, str(e))

        # Test 4: List all RACs
        try:
            response = self.session.get(f"{BASE_URL}/racs")
            
            if response.status_code == 200:
                racs = response.json()
                if isinstance(racs, list) and len(racs) >= len(self.created_racs):
                    self.log_result('racs', 'GET /racs - List all', True)
                else:
                    self.log_result('racs', 'GET /racs - List all', False, f"Expected list with at least {len(self.created_racs)} items")
            else:
                self.log_result('racs', 'GET /racs - List all', False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result('racs', 'GET /racs - List all', False, str(e))

        # Test 5: List RACs by Colaborador
        try:
            response = self.session.get(f"{BASE_URL}/racs/colaborador/{colaborador_id}")
            
            if response.status_code == 200:
                racs = response.json()
                if isinstance(racs, list) and len(racs) >= len(self.created_racs):
                    self.log_result('racs', 'GET /racs/colaborador/{id} - List by colaborador', True)
                else:
                    self.log_result('racs', 'GET /racs/colaborador/{id} - List by colaborador', False, f"Expected at least {len(self.created_racs)} RACs")
            else:
                self.log_result('racs', 'GET /racs/colaborador/{id} - List by colaborador', False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result('racs', 'GET /racs/colaborador/{id} - List by colaborador', False, str(e))

        # Test 6: Update RAC
        if self.created_racs:
            try:
                rac_id = self.created_racs[0]
                new_future_date = (datetime.utcnow() + timedelta(days=90)).isoformat()
                update_data = {
                    "data_vencimento": new_future_date,
                    "observacoes": "Data de vencimento atualizada"
                }
                
                response = self.session.put(f"{BASE_URL}/racs/{rac_id}", json=update_data)
                
                if response.status_code == 200:
                    rac = response.json()
                    if rac.get('status') == 'valido':
                        self.log_result('racs', 'PUT /racs/{id} - Update RAC', True)
                        self.log_result('racs', 'Status recalculation on update', True)
                    else:
                        self.log_result('racs', 'PUT /racs/{id} - Update RAC', False, f"Status not recalculated: {rac.get('status')}")
                else:
                    self.log_result('racs', 'PUT /racs/{id} - Update RAC', False, f"Status: {response.status_code}")
                    
            except Exception as e:
                self.log_result('racs', 'PUT /racs/{id} - Update RAC', False, str(e))

        # Test 7: Create RAC with invalid colaborador_id (should return 404)
        try:
            fake_colaborador_id = str(uuid.uuid4())
            rac_data = {
                "colaborador_id": fake_colaborador_id,
                "categoria": "RAC 04",
                "tipo": "Test Invalid",
                "codigo": "TEST-001",
                "data_vencimento": (datetime.utcnow() + timedelta(days=30)).isoformat()
            }
            
            response = self.session.post(f"{BASE_URL}/racs", json=rac_data)
            
            if response.status_code == 404:
                self.log_result('racs', 'POST /racs - Invalid colaborador (404)', True)
            else:
                self.log_result('racs', 'POST /racs - Invalid colaborador (404)', False, f"Expected 404, got {response.status_code}")
                
        except Exception as e:
            self.log_result('racs', 'POST /racs - Invalid colaborador (404)', False, str(e))

    def test_dashboard_api(self):
        """Test Dashboard API with statistics"""
        print("\n=== TESTING DASHBOARD API ===")
        
        try:
            response = self.session.get(f"{BASE_URL}/dashboard")
            
            if response.status_code == 200:
                dashboard = response.json()
                
                # Check required fields
                required_fields = [
                    'total_colaboradores', 'total_racs', 'racs_validos', 
                    'racs_vencendo', 'racs_vencidos', 'racs_proximos_7_dias'
                ]
                
                missing_fields = [field for field in required_fields if field not in dashboard]
                
                if not missing_fields:
                    self.log_result('dashboard', 'GET /dashboard - All required fields', True)
                    
                    # Verify data types and logic
                    if (isinstance(dashboard['total_colaboradores'], int) and 
                        isinstance(dashboard['total_racs'], int) and
                        isinstance(dashboard['racs_proximos_7_dias'], list)):
                        
                        self.log_result('dashboard', 'Dashboard data types validation', True)
                        
                        # Check if totals make sense
                        total_status = (dashboard['racs_validos'] + 
                                      dashboard['racs_vencendo'] + 
                                      dashboard['racs_vencidos'])
                        
                        if total_status == dashboard['total_racs']:
                            self.log_result('dashboard', 'Dashboard statistics calculation', True)
                        else:
                            self.log_result('dashboard', 'Dashboard statistics calculation', False, 
                                          f"Status sum ({total_status}) != total_racs ({dashboard['total_racs']})")
                    else:
                        self.log_result('dashboard', 'Dashboard data types validation', False, "Invalid data types")
                else:
                    self.log_result('dashboard', 'GET /dashboard - All required fields', False, f"Missing: {missing_fields}")
            else:
                self.log_result('dashboard', 'GET /dashboard - Response', False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result('dashboard', 'GET /dashboard - Response', False, str(e))

    def test_cascade_delete(self):
        """Test cascade delete - deleting colaborador should delete their RACs"""
        print("\n=== TESTING CASCADE DELETE ===")
        
        if not self.created_colaboradores:
            self.log_result('colaboradores', 'Cascade delete test', False, "No colaboradores to test")
            return

        try:
            # Get RACs count before delete
            colaborador_id = self.created_colaboradores[0]
            response = self.session.get(f"{BASE_URL}/racs/colaborador/{colaborador_id}")
            racs_before = len(response.json()) if response.status_code == 200 else 0
            
            # Delete colaborador
            response = self.session.delete(f"{BASE_URL}/colaboradores/{colaborador_id}")
            
            if response.status_code == 200:
                # Check if RACs were deleted
                response = self.session.get(f"{BASE_URL}/racs/colaborador/{colaborador_id}")
                racs_after = len(response.json()) if response.status_code == 200 else 0
                
                if racs_after == 0 and racs_before > 0:
                    self.log_result('colaboradores', 'DELETE /colaboradores/{id} - Cascade delete', True)
                    # Remove from our tracking
                    self.created_colaboradores.remove(colaborador_id)
                else:
                    self.log_result('colaboradores', 'DELETE /colaboradores/{id} - Cascade delete', False, 
                                  f"RACs not deleted: before={racs_before}, after={racs_after}")
            else:
                self.log_result('colaboradores', 'DELETE /colaboradores/{id} - Cascade delete', False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result('colaboradores', 'DELETE /colaboradores/{id} - Cascade delete', False, str(e))

    def test_rac_delete(self):
        """Test individual RAC deletion"""
        print("\n=== TESTING RAC DELETE ===")
        
        if self.created_racs:
            try:
                rac_id = self.created_racs[0]
                response = self.session.delete(f"{BASE_URL}/racs/{rac_id}")
                
                if response.status_code == 200:
                    self.log_result('racs', 'DELETE /racs/{id} - Delete RAC', True)
                    self.created_racs.remove(rac_id)
                else:
                    self.log_result('racs', 'DELETE /racs/{id} - Delete RAC', False, f"Status: {response.status_code}")
                    
            except Exception as e:
                self.log_result('racs', 'DELETE /racs/{id} - Delete RAC', False, str(e))

    def cleanup_remaining_data(self):
        """Clean up any remaining test data"""
        print("\n=== CLEANUP ===")
        
        # Delete remaining RACs
        for rac_id in self.created_racs[:]:
            try:
                self.session.delete(f"{BASE_URL}/racs/{rac_id}")
                self.created_racs.remove(rac_id)
            except:
                pass
        
        # Delete remaining colaboradores
        for colaborador_id in self.created_colaboradores[:]:
            try:
                self.session.delete(f"{BASE_URL}/colaboradores/{colaborador_id}")
                self.created_colaboradores.remove(colaborador_id)
            except:
                pass

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        
        total_passed = 0
        total_failed = 0
        
        for category, results in self.test_results.items():
            passed = results['passed']
            failed = results['failed']
            total_passed += passed
            total_failed += failed
            
            print(f"\n{category.upper()}:")
            print(f"  ✅ Passed: {passed}")
            print(f"  ❌ Failed: {failed}")
            
            if results['errors']:
                print(f"  Errors:")
                for error in results['errors']:
                    print(f"    - {error}")
        
        print(f"\nOVERALL:")
        print(f"  ✅ Total Passed: {total_passed}")
        print(f"  ❌ Total Failed: {total_failed}")
        print(f"  📊 Success Rate: {(total_passed/(total_passed+total_failed)*100):.1f}%" if (total_passed+total_failed) > 0 else "N/A")

    def run_all_tests(self):
        """Run all tests in order"""
        print("Starting RAC Management System Backend Tests")
        print(f"Testing against: {BASE_URL}")
        print("="*60)
        
        # Test in logical order
        self.test_colaboradores_crud()
        self.test_racs_crud()
        self.test_dashboard_api()
        self.test_cascade_delete()
        self.test_rac_delete()
        
        # Cleanup
        self.cleanup_remaining_data()
        
        # Print summary
        self.print_summary()
        
        return self.test_results

if __name__ == "__main__":
    test_suite = RACTestSuite()
    results = test_suite.run_all_tests()
    
    # Exit with error code if any tests failed
    total_failed = sum(result['failed'] for result in results.values())
    sys.exit(1 if total_failed > 0 else 0)