# Python SQL DDL dependency parser
import re
from collections import defaultdict
from pathlib import Path


def extract_sql_dependencies(sql_text: str) -> dict[str, list[str]]:
    """
    Parses legacy SQL view DDL to identify base table dependencies
    and procedural package/function calls for migration sequencing.
    """
    cleaned_sql = re.sub(r"--.*?$", "", sql_text, flags=re.MULTILINE)
    cleaned_sql = re.sub(r"/\*.*?\*/", "", cleaned_sql, flags=re.DOTALL)

    table_pattern = re.compile(r"\b(?:FROM|JOIN)\s+([a-zA-Z0-9_.$]+)", re.IGNORECASE)
    package_pattern = re.compile(r"\b([a-zA-Z0-9_]+\.[a-zA-Z0-9_]+)\s*\(", re.IGNORECASE)

    tables = sorted({match.upper() for match in table_pattern.findall(cleaned_sql)})
    packages = sorted(
        {
            match.upper()
            for match in package_pattern.findall(cleaned_sql)
            if not match.upper().startswith(("NVL.", "SUM.", "COUNT.", "MAX.", "MIN."))
        }
    )

    return {"base_tables": tables, "procedural_calls": packages}


if __name__ == "__main__":
    sample_view_ddl = """
    CREATE OR REPLACE VIEW GL_JOURNAL_DETAIL_V AS
    SELECT
        jh.je_header_id,
        jl.je_line_num,
        GL_SECURITY_PKG.GET_LEDGER_ACCESS(jh.ledger_id) AS access_flag,
        cc.segment1 AS company_code,
        jl.accounted_dr,
        jl.accounted_cr
    FROM gl_je_headers jh
    JOIN gl_je_lines jl ON jh.je_header_id = jl.je_header_id
    JOIN gl_code_combinations cc ON jl.code_combination_id = cc.code_combination_id
    WHERE jh.status = 'P';
    """

    dependencies = extract_sql_dependencies(sample_view_ddl)
    print("Base Tables:", dependencies["base_tables"])
    print("Procedural Calls to Refactor:", dependencies["procedural_calls"])

