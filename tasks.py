from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.PDF import PDF
from RPA.Tables import Tables
import os
from RPA.Archive import Archive

def open_order_website():
    browser.goto("https://robotsparebinindustries.com/#/robot-order")
    

def download_order_file():
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/orders.csv", overwrite=True)

def read_data_from_csv():
    lib = Tables()
    employee_table = lib.read_table_from_csv(path="orders.csv", header=True)
    print("CSV file read successfully.")
    return employee_table

def close_popup():
    page = browser.page()
    if page.locator("text=OK").is_visible():
        page.click("text=OK")

def save_receipt(order_number):
    pdf = PDF()
    page = browser.page()
    receipt_html = page.locator("#receipt").inner_html()
    img_path = take_screenshot(order_number)
    combined_html = f"""
    <html>
        <body style="font-family: Arial, sans-serif; text-align: center;">
            <div style="margin-bottom: 20px;">
                {receipt_html}
            </div>
            <div>
                <img src="{img_path}" style="width: 250px; height: 250px; align: center;"/>
            </div>
        </body>
    </html>
    """
    output_path = f"output/repo/receipt_{order_number}.pdf"
    pdf.html_to_pdf(combined_html, output_path)
    return output_path

def take_screenshot(order_number):
    page = browser.page()
    page.wait_for_load_state("domcontentloaded")
    output_path = f"output/img/robot_{order_number}.png"
    page.locator("#robot-preview-image").screenshot(path=output_path,timeout=800)
    return output_path


def order_results(order_number):
    page = browser.page()
    page.wait_for_load_state("domcontentloaded")
    receipt_pdf = save_receipt(order_number)
    
    print(f" Order {order_number} saved to {receipt_pdf}")

def system_error():
    page =browser.page()
    
    while True:
        if page.locator(".alert.alert-danger").is_visible():
            page.click("#order")
        else:
            break

def place_orders_from_table():
    data = read_data_from_csv()
    page = browser.page()
    os.makedirs("output", exist_ok=True)

    for row in data:
        close_popup()

        page.select_option("#head", row["Head"])
        page.click(f"input[value='{row['Body']}']")
        page.fill("input[type='number']", str(row["Legs"]))
        page.fill("#address", str(row["Address"]))
        page.click("#order")
        system_error()
        order_results(row["Order number"])
        page.click("#order-another")  # prepare for next order


def zip_receipts(output_folder="output", zip_name="receipts.zip"):
    archive = Archive()
    archive.archive_folder_with_zip(
        folder=output_folder+"/repo",
        archive_name=os.path.join(output_folder, zip_name),
        recursive=True
    )
    print(f"Receipts zipped into {zip_name}")

@task
def minimal_task():
    browser.configure(slowmo=900,
                      headless=False
                      )
    open_order_website()
    download_order_file()
    place_orders_from_table()
    zip_receipts()
