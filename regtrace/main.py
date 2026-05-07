import os
from dotenv import load_dotenv
from pipeline.state import get_initial_state
from pipeline.graph import app

load_dotenv()

def main():
    print("=" * 55)
    print("  RegTrace — Full Pipeline (CLI mode)")
    print("=" * 55)
    pdfs = [f for f in os.listdir("./data") if f.endswith(".pdf")]
    if not pdfs:
        print("\n No PDF in data/ folder.")
        print("  Download: https://www.bis.org/publ/bcbs189.pdf")
        return
    print(f"\n PDF: {pdfs[0]}")
    query = "Find all compliance obligations and check coverage gaps"
    state = get_initial_state(query)
    result = app.invoke(state)
    s = result
    print(f"\n Obligations : {len(s['obligations'])}")
    print(f" Covered     : {sum(1 for r in s['coverage_results'] if r.get('coverage')=='Fully Covered')}")
    print(f" Partial     : {sum(1 for r in s['coverage_results'] if r.get('coverage')=='Partially Covered')}")
    print(f" Gaps        : {sum(1 for r in s['coverage_results'] if r.get('coverage')=='Gap')}")
    print(f"\n--- MEMO ---\n{result['final_memo'][:800]}...")
    with open("compliance_memo.txt","w",encoding="utf-8") as f:
        f.write(result["final_memo"])
    print("\n Memo saved to compliance_memo.txt")
    print("=" * 55)

if __name__ == "__main__":
    main()
