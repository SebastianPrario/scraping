import os
import asyncio
import io
import pdfplumber
import pandas as pd
from dotenv import load_dotenv
from playwright.async_api import async_playwright
from datetime import datetime
import base64

# Load environment variables
load_dotenv()

async def process_pdf(pdf_content):
    """Extracts the line with TOTALES AGRUPADOS from the PDF and returns its values."""
    try:
        with pdfplumber.open(io.BytesIO(pdf_content)) as pdf:
            # Search through all pages for the line with TOTALES AGRUPADOS
            for page in pdf.pages:
                text = page.extract_text()
                
                if not text:
                    continue
                
                lines = text.split('\n')
                # Look for the line containing TOTALES AGRUPADOS
                for line in lines:
                    if 'TOTALES AGRUPADOS' in line.upper():
                        print(f"Line found: {line}")
                        values = line.split()
                        print(type(values))
                        return values
            
            print("Could not find 'TOTALES AGRUPADOS' in the PDF.")
            return None
    except Exception as e:
        print(f"Error processing PDF: {e}")
        return None

async def run_scraper():
    login_url = os.getenv("LOGIN_URL")
    username = os.getenv("USERNAME")
    password = os.getenv("PASSWORD")
    target_url = os.getenv("TARGET_URL")
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        print(f"Navigating to {login_url}...")
        await page.goto(login_url)

        # Login Logic
        print("Performing login...")
        await page.fill('input[name="username"]', username)
        await page.fill('input[name="password"]', password)
        await page.click('button[type="submit"]')

        # Wait for navigation after login
        await page.wait_for_load_state("networkidle")

        print(f"Login attempt finished. Current URL: {page.url}")
        
        # Wait a bit to ensure session is established
        await asyncio.sleep(3)
        
        # Usar fetch dentro del contexto de la página para obtener el PDF
        # Esto mantiene la sesión autenticada
        print(f"Fetching PDF from {target_url}...")
        
        pdf_base64 = await page.evaluate(f"""
            async () => {{
                const response = await fetch('{target_url}');
                const blob = await response.blob();
                return await new Promise((resolve) => {{
                    const reader = new FileReader();
                    reader.onloadend = () => {{
                        const base64 = reader.result.split(',')[1];
                        resolve(base64);
                    }};
                    reader.readAsDataURL(blob);
                }});
            }}
        """)
        
        if pdf_base64:
            # Decodificar el base64 a bytes
            pdf_content = base64.b64decode(pdf_base64)
            print(f"Downloaded {len(pdf_content)} bytes")
            
            # Create folder if doesn't exist
            pdf_folder = "PDFs_Descargados"
            if not os.path.exists(pdf_folder):
                os.makedirs(pdf_folder)
            
            # Save PDF with current date as filename
            fecha_actual = datetime.now().strftime("%Y-%m-%d")
            pdf_filename = os.path.join(pdf_folder, f"saldos_{fecha_actual}.pdf")
            with open(pdf_filename, 'wb') as f:
                f.write(pdf_content)
            print(f"PDF saved to {pdf_filename}")
            
            # Process the PDF and extract totals
            valores = await process_pdf(pdf_content)
            print(f"Valores extraídos: {valores}")
            
            # Save to Excel
            if valores:
                excel_folder = "Reportes_Excel"
                if not os.path.exists(excel_folder):
                    os.makedirs(excel_folder)
                
                excel_filename = os.path.join(excel_folder, "reportes.xlsx")
                
                # Extract values from the list
                # valores[0] = TOTALES, valores[1] = AGRUPADOS, valores[2] = saldo_total, valores[3] = saldo_no_cancelado
                saldo_total = valores[5] if len(valores) > 2 else ""
                saldo_no_cancelado = valores[3] if len(valores) > 3 else ""
                
                # Create new DataFrame with current data
                new_data = pd.DataFrame([{
                    'Fecha': fecha_actual,
                    'Saldo Total': saldo_total,
                    'Saldo No Cancelado': saldo_no_cancelado,
                }])
                
                # If Excel exists, read and append; otherwise create new
                if os.path.exists(excel_filename):
                    existing_df = pd.read_excel(excel_filename, sheet_name='Hoja1')
                    df = pd.concat([existing_df, new_data], ignore_index=True)
                else:
                    df = new_data
                
                # Save to Excel
                df.to_excel(excel_filename, sheet_name='Hoja1', index=False)
                print(f"Excel saved to {excel_filename}")
                print(f"Data added: Fecha={fecha_actual}, Saldo Total={saldo_total}, Saldo No Cancelado={saldo_no_cancelado}")
            else:
                print("No values to save to Excel")
        else:
            print("Failed to fetch PDF")
      
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run_scraper())
