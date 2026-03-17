from flask import Flask, request, render_template, jsonify
import json
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

from flask import Flask, request, render_template, jsonify
import json
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def analyze_gstr2b_data(gstr_data):
    """
    Analyze GSTR-2B JSON data and return analysis results
    """
    analysis = {
        'valid': True,
        'errors': [],
        'warnings': [],
        'summary': {},
        'details': {}
    }

    try:
        # Check if it's a valid GSTR-2B structure
        if 'data' not in gstr_data:
            analysis['errors'].append("Invalid GSTR-2B format: missing 'data' key")
            analysis['valid'] = False
            return analysis

        data = gstr_data['data']

        # Extract return period
        rtn_period = data.get('rtnprd', 'Unknown')
        analysis['details']['return_period'] = rtn_period

        # Analyze ITC Summary
        itc_summary = data.get('itcsumm', {})
        total_itc_available = 0
        total_itc_unavailable = 0

        if 'itcavl' in itc_summary:
            itc_avl = itc_summary['itcavl']
            # Calculate total available ITC
            for category in ['revsup', 'nonrevsup']:
                if category in itc_avl:
                    cat_data = itc_avl[category]
                    total_itc_available += cat_data.get('cgst', 0) + cat_data.get('sgst', 0) + cat_data.get('igst', 0) + cat_data.get('cess', 0)

        if 'itcunavl' in itc_summary:
            itc_unavl = itc_summary['itcunavl']
            # Calculate total unavailable ITC
            for category in ['revsup', 'nonrevsup']:
                if category in itc_unavl:
                    cat_data = itc_unavl[category]
                    total_itc_unavailable += cat_data.get('cgst', 0) + cat_data.get('sgst', 0) + cat_data.get('igst', 0) + cat_data.get('cess', 0)

        # Analyze B2B transactions
        b2b_invoices = []
        total_invoices = 0
        total_suppliers = 0
        total_invoice_value = 0
        total_tax_value = 0

        if 'docdata' in data and 'b2b' in data['docdata']:
            b2b_data = data['docdata']['b2b']
            total_suppliers = len(b2b_data)

            for supplier in b2b_data:
                supplier_gstin = supplier.get('ctin', 'Unknown')
                supplier_name = supplier.get('trdnm', 'Unknown')
                supplier_invoices = supplier.get('inv', [])

                for invoice in supplier_invoices:
                    total_invoices += 1
                    invoice_value = invoice.get('val', 0)
                    taxable_value = invoice.get('txval', 0)
                    cgst = invoice.get('cgst', 0)
                    sgst = invoice.get('sgst', 0)
                    igst = invoice.get('igst', 0)
                    cess = invoice.get('cess', 0)

                    total_invoice_value += invoice_value
                    total_tax_value += cgst + sgst + igst + cess

                    b2b_invoices.append({
                        'supplier_gstin': supplier_gstin,
                        'supplier_name': supplier_name,
                        'invoice_number': invoice.get('inum', 'N/A'),
                        'invoice_date': invoice.get('dt', 'N/A'),
                        'invoice_value': invoice_value,
                        'taxable_value': taxable_value,
                        'cgst': cgst,
                        'sgst': sgst,
                        'igst': igst,
                        'cess': cess,
                        'place_of_supply': invoice.get('pos', 'N/A'),
                        'invoice_type': invoice.get('typ', 'N/A'),
                        'reverse_charge': invoice.get('rev', 'N'),
                        'itc_available': invoice.get('itcavl', 'N'),
                        'irn': invoice.get('irn', ''),
                        'einvoice_status': 'Yes' if invoice.get('irn') else 'No'
                    })

        # Populate summary
        analysis['summary'] = {
            'return_period': rtn_period,
            'total_suppliers': total_suppliers,
            'total_invoices': total_invoices,
            'total_invoice_value': round(total_invoice_value, 2),
            'total_tax_value': round(total_tax_value, 2),
            'total_itc_available': round(total_itc_available, 2),
            'total_itc_unavailable': round(total_itc_unavailable, 2),
            'net_itc': round(total_itc_available - total_itc_unavailable, 2)
        }

        # Additional validations and insights
        if total_invoices == 0:
            analysis['warnings'].append("No invoices found in the GSTR-2B data")

        if total_suppliers == 0:
            analysis['warnings'].append("No suppliers found in the GSTR-2B data")

        # Check for potential issues
        einvoice_count = sum(1 for inv in b2b_invoices if inv['irn'])
        analysis['summary']['einvoice_count'] = einvoice_count
        analysis['summary']['einvoice_percentage'] = round((einvoice_count / total_invoices * 100), 2) if total_invoices > 0 else 0

        # Analyze tax distribution
        cgst_total = sum(inv['cgst'] for inv in b2b_invoices)
        sgst_total = sum(inv['sgst'] for inv in b2b_invoices)
        igst_total = sum(inv['igst'] for inv in b2b_invoices)
        cess_total = sum(inv['cess'] for inv in b2b_invoices)

        analysis['summary']['tax_breakdown'] = {
            'cgst': round(cgst_total, 2),
            'sgst': round(sgst_total, 2),
            'igst': round(igst_total, 2),
            'cess': round(cess_total, 2)
        }

        # Store detailed invoice data (limit to first 100 for performance)
        analysis['details']['invoices'] = b2b_invoices[:100]
        if len(b2b_invoices) > 100:
            analysis['warnings'].append(f"Showing first 100 of {len(b2b_invoices)} invoices. Full analysis contains more data.")

        analysis['details']['suppliers'] = list(set(inv['supplier_name'] for inv in b2b_invoices))

    except Exception as e:
        analysis['valid'] = False
        analysis['errors'].append(f"Error analyzing GSTR-2B data: {str(e)}")

    return analysis

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file and file.filename.endswith('.json'):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            with open(filepath, 'r') as f:
                gstr_data = json.load(f)

            analysis = analyze_gstr2b_data(gstr_data)

            # Clean up uploaded file
            os.remove(filepath)

            return jsonify(analysis)

        except json.JSONDecodeError:
            os.remove(filepath)
            return jsonify({'error': 'Invalid JSON file'}), 400
        except Exception as e:
            os.remove(filepath)
            return jsonify({'error': f'Error processing file: {str(e)}'}), 500
    else:
        return jsonify({'error': 'File must be a JSON file'}), 400

if __name__ == '__main__':
    app.run(debug=True)