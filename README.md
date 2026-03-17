# GST Invoice Analyzer

A web application that analyzes GSTR-2B JSON files and provides comprehensive insights including Input Tax Credit (ITC) analysis, supplier information, tax breakdowns, and compliance checks.

## Features

- **File Upload**: Upload GSTR-2B JSON files through a user-friendly web interface
- **ITC Analysis**: Detailed analysis of available and unavailable Input Tax Credit
- **Supplier Analysis**: Overview of all suppliers and their invoices
- **Tax Breakdown**: CGST, SGST, IGST, and CESS tax component analysis
- **E-Invoice Tracking**: Analysis of e-invoice adoption and compliance
- **Invoice Summary**: Comprehensive summary of all B2B transactions
- **Validation**: Checks for data integrity and completeness

## Installation

1. Clone the repository:
```bash
git clone https://github.com/siddharthdey27/GST-Invoice-Analyzer.git
cd GST-Invoice-Analyzer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python app.py
```

2. Open your web browser and navigate to `http://localhost:5000`

3. Upload a GSTR-2B JSON file using the drag-and-drop interface or file browser

4. View the analysis results including:
   - GSTR-2B validation status
   - ITC availability summary
   - Tax breakdown analysis
   - Supplier and invoice overview
   - E-invoice compliance metrics

## GSTR-2B JSON Format

The application expects GSTR-2B return data in the following JSON structure:

```json
{
  "data": {
    "rtnprd": "042025",
    "itcsumm": {
      "itcavl": {
        "revsup": {
          "cgst": 155.88,
          "sgst": 155.88,
          "igst": 0,
          "cess": 0,
          "txval": 6235
        },
        "nonrevsup": {
          "cgst": 1141197.74,
          "sgst": 1141197.74,
          "igst": 0,
          "cess": 0
        }
      },
      "itcunavl": {
        "nonrevsup": {
          "cgst": 230.36,
          "sgst": 230.36,
          "igst": 0,
          "cess": 0
        }
      }
    },
    "docdata": {
      "b2b": [
        {
          "ctin": "27AABCL0123F1Z4",
          "trdnm": "LAKELAND CHEMICALS (INDIA) LIMITED",
          "supfildt": "09-05-2025",
          "supprd": "042025",
          "inv": [
            {
              "val": 114743,
              "sgst": 8751.6,
              "cgst": 8751.6,
              "igst": 0,
              "cess": 0,
              "txval": 97240,
              "inum": "LCIL/25-26/00002",
              "dt": "01-04-2025",
              "pos": "27",
              "typ": "R",
              "rev": "N",
              "itcavl": "Y",
              "irn": "4586285af0925dbf7d56f8a709fba0c35d912ba3977f95534e8e9cc6d67b3548",
              "irngendate": "01-04-2025",
              "imsStatus": "N",
              "srctyp": "E-Invoice"
            }
          ]
        }
      ]
    }
  }
}
```

## Analysis Features

- **ITC Summary**: Calculates total available and unavailable ITC across all categories
- **Supplier Metrics**: Number of suppliers, total invoices, and transaction values
- **Tax Distribution**: Breakdown of CGST, SGST, IGST, and CESS amounts
- **E-Invoice Compliance**: Percentage of e-invoices vs regular invoices
- **Invoice Details**: Tabular view of all invoices with key information
- **Data Validation**: Ensures proper GSTR-2B JSON structure and required fields

## Key Fields Analyzed

- **ITC Summary**: Available and unavailable input tax credit
- **B2B Transactions**: Business-to-business purchase invoices
- **Supplier Information**: GSTIN, trade name, filing details
- **Invoice Details**: Value, taxes, dates, e-invoice status
- **Tax Components**: CGST, SGST, IGST, CESS breakdown
- **Compliance Indicators**: E-invoice adoption, ITC eligibility

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Frontend**: HTML5, CSS3, JavaScript
- **File Handling**: Werkzeug for secure file uploads
- **Data Processing**: JSON parsing and validation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

This project is open source and available under the MIT License.