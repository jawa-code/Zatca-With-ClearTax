# ERPNext ZATCA Integration App

This app integrates **ERPNext** with the **ZATCA (Zakat, Tax and Customs Authority)** e-invoicing system in compliance with Saudi Arabia’s regulations. It uses the **ClearTax APIs** to enable seamless generation, validation, and submission of e-invoices, ensuring alignment with ZATCA’s Phase 1 and Phase 2 requirements.

---

## Features

- **Integration with ZATCA via ClearTax APIs**: Automates e-invoicing workflows for compliance with ZATCA regulations.
- **Invoice Generation**: Supports generation of XML-compliant invoices.
- **Validation**: Ensures invoices meet ZATCA's technical standards.
- **Submission**: Facilitates submission of invoices to ZATCA.
- **Error Handling**: Handles API errors gracefully and logs details for troubleshooting.
- **User-Friendly Interface**: Designed for simplicity, with easy configuration and integration within ERPNext.

---

## Requirements

- **ERPNext Version**: 13 or higher.
- **ClearTax Account**: Access credentials for ClearTax APIs.
- **ZATCA Compliance**: Ensure that the necessary organizational and tax configurations are complete in ERPNext.

---

## Installation

1. **Clone the Repository**:
   ```bash
   bench get-app zatca_with_cleartax
   ```

2. **Install the App on Your Site**:
   ```bash
   bench --site [site_name] install-app zatca_with_cleartax
   ```

3. **Migrate Database** (if needed):
   ```bash
   bench migrate
   ```

4. **Restart Bench**:
   ```bash
   bench restart
   ```

---

## Configuration

1. **Set Up API Credentials**:
   - Go to **ClearTax Settings** in ERPNext.
   - Enter your ClearTax API key, secret, and endpoint.

2. **Enable Integration**:
   - Toggle the "Enable ZATCA Integration" option in settings.

3. **Configure E-Invoicing**:
   - Ensure customer VAT details are properly set up in ERPNext.
   - Set up invoice formats that align with ZATCA's e-invoicing requirements.

---

## Support

If you encounter issues or need assistance, please create an issue in the repository or contact the development team.

---

## License

This project is licensed under the [MIT License](LICENSE). 

---
