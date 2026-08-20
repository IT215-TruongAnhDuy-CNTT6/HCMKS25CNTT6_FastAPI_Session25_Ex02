import os
import uuid
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status

app = FastAPI()
UPLOAD_FOLDER = Path("storage/documents")

# Định nghĩa danh sách hợp lệ
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".ppt", ".pptx"}
ALLOWED_DOCUMENT_TYPES = {"lecture", "assignment", "reference"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):
    # 1. Kiểm tra tiêu đề không được để trống
    if not title.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên tài liệu không được để trống"
        )

    # 2. Kiểm tra loại tài liệu (document_type)
    if document_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Loại tài liệu không hợp lệ"
        )

    # 3. Chuẩn hóa mã môn học thành chữ hoa
    normalized_course_code = course_code.strip().upper()

    # 4. Kiểm tra tên file và lấy phần mở rộng bằng Path.suffix (chuyển về chữ thường)
    if not document.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên file không hợp lệ"
        )
    
    file_path_obj = Path(document.filename)
    extension = file_path_obj.suffix.lower()

    if not extension or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File type is not allowed"
        )

    # 5. Đọc nội dung file để kiểm tra kích thước và file rỗng
    content = await document.read()
    file_size = len(content)

    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File không được rỗng"
        )

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File không được vượt quá 10 MB"
        )

    # 6. Tạo thư mục lưu trữ tự động nếu chưa tồn tại
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    # 7. Đổi tên file bằng UUID để đảm bảo tính duy nhất và an toàn
    unique_filename = f"{uuid.uuid4()}{extension}"
    file_path = UPLOAD_FOLDER / unique_filename

    # 8. Lưu file xuống server
    with open(file_path, "wb") as output_file:
        output_file.write(content)

    # 9. Trả về kết quả kèm thông tin tên file gốc và tên file trên server
    return {
        "success": True,
        "data": {
            "title": title.strip(),
            "course_code": normalized_course_code,
            "document_type": document_type,
            "description": description,
            "original_filename": document.filename,
            "saved_filename": unique_filename,
            "file_path": str(file_path),
        },
    }