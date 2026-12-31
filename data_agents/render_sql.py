"""Render Snowflake deployment SQL for an existing dedicated schema."""
import argparse
import csv
from datetime import date
from decimal import Decimal
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def identifier(value):
    if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,254}', value):
        raise ValueError('Use an unquoted Snowflake identifier with letters, digits or underscores.')
    return value.upper()


def quoted(value):
    return "'" + value.replace("'", "''") + "'"


def data_rows(filename, types):
    result = []
    with (ROOT / 'data' / filename).open(encoding='utf-8', newline='') as file:
        for row in list(csv.reader(file))[1:]:
            if len(row) != len(types):
                raise ValueError('Unexpected CSV column count')
            values = []
            for value, kind in zip(row, types):
                if kind == 'int':
                    values.append(str(int(value)))
                elif kind == 'decimal':
                    number = Decimal(value)
                    if not number.is_finite():
                        raise ValueError('Expected finite decimal')
                    values.append(str(number))
                elif kind == 'date':
                    values.append('TO_DATE(' + quoted(date.fromisoformat(value).isoformat()) + ')')
                else:
                    values.append(quoted(value))
            result.append('  (' + ', '.join(values) + ')')
    return ',\n'.join(result)


def render(database, schema, warehouse):
    replacements = {
        '__DATABASE__': identifier(database), '__SCHEMA__': identifier(schema),
        '__WAREHOUSE__': identifier(warehouse),
        '__SALES_ROWS__': data_rows('sales.csv', ['int', 'date', 'text', 'text', 'int', 'decimal']),
        '__INVENTORY_ROWS__': data_rows('inventory.csv', ['text', 'text', 'text', 'int', 'int']),
    }
    scripts = []
    for path in sorted((ROOT / 'sql').glob('*.tmpl')):
        content = path.read_text(encoding='utf-8')
        for key, value in replacements.items():
            content = content.replace(key, value)
        scripts.append('-- ' + path.name + '\n' + content)
    return '\n'.join(scripts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('database', 'schema', 'warehouse'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--output', default='deploy.sql')
    args = parser.parse_args()
    try:
        sql = render(args.database, args.schema, args.warehouse)
    except ValueError as error:
        parser.error(str(error))
    Path(args.output).write_text(sql, encoding='utf-8')
    print(f'Wrote {args.output}')


if __name__ == '__main__':
    main()
