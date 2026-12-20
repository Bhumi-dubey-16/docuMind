import pytest
pytest.importorskip("psycopg")
pytest.importorskip("sentence_transformers") 
import retrieval
import tools
try:
    retrieval.connect().close()
except Exception:
    pytest.skip("no database here", allow_module_level=True)                     

def test_company_2_cannot_see_company_1_ticket():
    result = tools.get_ticket_status("T205", 2)   

    assert "error" in result
def test_company_2__cannot_see_company_1_ticket():
    result = tools.get_employee("E201", 1)   

    assert "error" in result
def test_company_1__cannot_see_company_2_ticket():
    result = tools.get_employee("E102", 2)   

    assert "error" in result
def test_company_2_can_see_its_own_employee():
    result = tools.get_employee("E201", 2)   

    assert result["name"] == "Nisha Verma"

def test_company_1_can_see_its_own_ticket():
    result = tools.get_ticket_status("T205", 1)

    assert result["status"] == "in progress"




def test_retrieval():
    conn = retrieval.connect()
    rows = retrieval.keyword_search(conn, "dog Pawsday", 1)  
    assert rows == []       
def test_retrieval_2():
    conn = retrieval.connect()
    rows = retrieval.keyword_search(conn, "dog Pawsday", 2)  
    assert rows != []                   
