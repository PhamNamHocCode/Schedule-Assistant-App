import re
from datetime import datetime, timedelta
from underthesea import word_tokenize
from dateutil.parser import parse as dateutil_parse

# ====================================================================
# BƯỚC 1: PHÂN ĐOẠN TỪ & TIỀN XỬ LÝ (Preprocessing)
# ====================================================================

def preprocess(text: str) -> str:
    """
    Chuẩn hóa câu tiếng Việt
    - Chuyển chữ thường
    - Ghép các cụm từ quan trọng (thứ 2, ngày mai...)
    - Xử lý viết tắt
    """
    text = text.lower().strip()
    text = re.sub(r'\s+', ' ', text)  # Loại bỏ khoảng trắng thừa
    
    # Ghép các cụm từ thời gian (để tránh NER/dateutil làm sai)
    replacements = {
        # Thứ trong tuần (có dấu)
        'thứ hai': 'thứ_2', 'thứ ba': 'thứ_3', 'thứ tư': 'thứ_4',
        'thứ năm': 'thứ_5', 'thứ sáu': 'thứ_6', 'thứ bảy': 'thứ_7',
        'thứ 2': 'thứ_2', 'thứ 3': 'thứ_3', 'thứ 4': 'thứ_4',
        'thứ 5': 'thứ_5', 'thứ 6': 'thứ_6', 'thứ 7': 'thứ_7',
        'chủ nhật': 'chủ_nhật',
        
        # Thứ trong tuần (không dấu)
        'thu hai': 'thứ_2', 'thu ba': 'thứ_3', 'thu tu': 'thứ_4',
        'thu nam': 'thứ_5', 'thu sau': 'thứ_6', 'thu bay': 'thứ_7',
        'thu 2': 'thứ_2', 'thu 3': 'thứ_3', 'thu 4': 'thứ_4',
        'thu 5': 'thứ_5', 'thu 6': 'thứ_6', 'thu 7': 'thứ_7',
        'chu nhat': 'chủ_nhật',
        
        # Viết tắt (phải thêm khoảng trắng để tránh false positive)
        ' t2 ': ' thứ_2 ', ' t2,': ' thứ_2,', ' t3 ': ' thứ_3 ', ' t4 ': ' thứ_4 ',
        ' t5 ': ' thứ_5 ', ' t6 ': ' thứ_6 ', ' t7 ': ' thứ_7 ',
        ' cn ': ' chủ_nhật ', ' cn,': ' chủ_nhật,',
        
        # Thời gian tương đối
        'ngày mai': 'ngày_mai', 'ngay mai': 'ngày_mai',
        'ngày kia': 'ngày_kia', 'ngay kia': 'ngày_kia',
        'hôm nay': 'hôm_nay', 'hom nay': 'hôm_nay',
        'cuối tuần': 'cuối_tuần', 'cuoi tuan': 'cuối_tuần',
        'tuần sau': 'tuần_sau', 'tuan sau': 'tuần_sau',
        'tuần tới': 'tuần_tới', 'tuan toi': 'tuần_tới',
        
        # Nhắc nhở (xử lý viết tắt)
        'nhac': 'nhắc',
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    return text

# ====================================================================
# BƯỚC 2: TRÍCH XUẤT THỰC THỂ (Entity Extraction - Rule-based)
# ====================================================================

def extract_entities(text: str) -> dict:
    """
    Trích xuất các thực thể từ câu bằng regex (Rule-based)
    Không dùng NER của Underthesea vì độ chính xác thấp với câu lịch
    
    Returns:
        {
            "time_strings": [...],  # Các chuỗi thời gian tìm thấy
            "location": str,        # Địa điểm
            "reminder_minutes": int,# Số phút nhắc trước
            "duration_minutes": int # Thời lượng sự kiện
        }
    """
    entities = {
        "time_strings": [],
        "location": None,
        "reminder_minutes": 0,
        "duration_minutes": None
    }
    
    # 1. Trích xuất NHẮC NHỞ (Reminder)
    # Pattern: "nhắc trước X phút/giờ", "nhắc X phút/giờ", "X phút trước nhắc"
    reminder_patterns = [
        r'nhắc\s+(?:trước\s+)?(\d+|một)\s*(phút|giờ|tiếng)',  # "nhắc trước 10 phút"
        r'nhắc\s+(\d+)p',                                        # "nhắc 5p"
        r'(\d+)\s*phút\s+trước\s+nhắc',                      # "10 phút trước nhắc"
        r'(\d+)\s*(giờ|tiếng)\s+trước\s+nhắc',           # "1 giờ trước nhắc"
    ]
    
    for i, pattern in enumerate(reminder_patterns):
        match = re.search(pattern, text)
        if match:
            value_str = match.group(1)
            value = 1 if value_str == 'một' else int(value_str)
            
            # Kiểm tra đơn vị (nếu có)
            if len(match.groups()) > 1 and match.group(2):
                unit = match.group(2)
                if unit in ['giờ', 'tiếng']:
                    value *= 60
            elif i == 1:  # Pattern "nhắc 5p" - mặc định phút
                pass
            elif i == 3:  # Pattern "1 giờ trước nhắc"
                value *= 60
            
            entities["reminder_minutes"] = value
            break
    
    # 2. Trích xuất THỜI LƯỢNG (Duration)
    # Pattern: "trong X phút/giờ"
    duration_match = re.search(r'trong\s+(\d+|một)\s*(phút|giờ|tiếng)', text)
    if duration_match:
        value_str = duration_match.group(1)
        value = 1 if value_str == 'một' else int(value_str)
        unit = duration_match.group(2)
        
        if unit in ['giờ', 'tiếng']:
            value *= 60
        
        entities["duration_minutes"] = value
    
    # 3. Trích xuất ĐỊA ĐIỂM (Location)
    # Pattern: "ở X", "tại X", "phòng X", "nhà hàng X"
    location_patterns = [
        r'(?:ở|tại)\s+([a-zA-Zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s\d]+?)(?=\s*(?:lúc|nhắc|trong|$|,))',
        r'(phòng\s+\d+)',
        r'(nhà\s+hàng\s+[a-zA-Z0-9]+)',
        r'(văn\s+phòng)',
        r'(công\s+ty)',
        r'(thư\s+viện)',
    ]
    
    for pattern in location_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            entities["location"] = match.group(1).strip()
            break
    
    # 4. Trích xuất THỜI GIAN (Time strings)
    # Thu thập tất cả pattern thời gian để parse sau
    time_patterns = [
        r'\d{1,2}h\d{1,2}',       # 10h30
        r'\d{1,2}:\d{1,2}',       # 10:30
        r'\d{1,2}h',              # 10h
        r'\d{1,2}\s*giờ',         # 10 giờ
        r'sáng|trưa|chiều|tối',   # Buổi trong ngày
        r'ngày_mai|ngày_kia|hôm_nay',
        r'thứ_\d|chủ_nhật',
        r'tuần_sau|tuần_tới|cuối_tuần',
    ]
    
    for pattern in time_patterns:
        matches = re.findall(pattern, text)
        entities["time_strings"].extend(matches)
    
    return entities

# ====================================================================
# BƯỚC 3: TRÍCH XUẤT TÊN SỰ KIỆN (Event Name Extraction)
# ====================================================================

def extract_event_name(original_text: str, entities: dict) -> str:
    """
    Trích xuất tên sự kiện bằng cách loại bỏ các thành phần đã nhận diện
    """
    text = original_text
    
    # Loại bỏ địa điểm (ưu tiên loại trước)
    if entities.get("location"):
        text = text.replace(entities["location"], '')
        text = re.sub(r'(?:ở|tại)\s+', '', text)
    
    # Loại bỏ nhắc nhở (nhiều pattern)
    text = re.sub(r',?\s*nhắc\s+(?:trước\s+)?\d+\s*(?:phút|giờ|tiếng|p)', '', text)
    text = re.sub(r'\d+\s+phút\s+trước\s+nhắc,?\s*', '', text)  # "10 phút trước nhắc"
    
    # Loại bỏ thời lượng
    text = re.sub(r',?\s*trong\s+\d+\s*(?:phút|giờ|tiếng)', '', text)
    
    # Loại bỏ thời gian tương đối (X phút nữa, X giờ nữa)
    text = re.sub(r'\d+\s*(?:phút|phut|giờ|gio|tiếng|tieng)\s*(?:nữa|nua)', '', text, flags=re.IGNORECASE)
    
    # Loại bỏ các pattern thời gian (ưu tiên pattern cụ thể trước)
    # Loại bỏ các pattern thời gian (ưu tiên pattern cụ thể trước)
    time_removal_patterns = [
        r'lúc\s+\d{1,2}\s*giờ\s*(?:\d{1,2})?\s*(?:sáng|sang|trưa|trua|chiều|chieu|tối|toi)?',  # "lúc 10 giờ", "lúc 10 giờ sáng"
        r'lúc\s+\d{1,2}[h:]?\d{0,2}\s*(?:sáng|sang|trưa|trua|chiều|chieu|tối|toi)?',  # "lúc 10h", "luc 10h sang"
        r'\d{1,2}[h:]\d{1,2}\s*(?:sáng|sang|trưa|trua|chiều|chieu|tối|toi)?',        # "10h30", "10:30 sang"
        r'\d{1,2}h\s*(?:\d{1,2})?\s*(?:sáng|sang|trưa|trua|chiều|chieu|tối|toi)?',   # "10h", "10h sang"
        r'\d{1,2}\s*giờ\s*(?:\d{1,2})?\s*(?:sáng|sang|trưa|trua|chiều|chieu|tối|toi)?',  # "10 giờ sang"
        r'\d{1,2}\s*gio\s*(?:\d{1,2})?\s*(?:sáng|sang|trưa|trua|chiều|chieu|tối|toi)?',   # Không dấu "gio"
        r'\b(?:sáng|sang)(?:\s+mai|\s+nay)?\b',                    # "sáng", "sang mai"
        r'\b(?:chiều|chieu)(?:\s+mai|\s+nay)?\b',                 # "chiều", "chieu nay"
        r'\b(?:tối|toi)(?:\s+mai|\s+nay)?\b',                     # "tối", "toi nay"
        r'\b(?:trưa|trua)(?:\s+mai|\s+nay)?\b',                   # "trưa", "trua"
        r'ngày_mai|ngày_kia|hôm_nay',
        r'thứ_\d+(?:\s+(?:này|tới|sau))?',                        # "thứ_2", "thứ_3 tới"
        r'chủ_nhật(?:\s+(?:này|tới|sau))?',
        r'tuần_sau|tuần_tới|cuối_tuần',
        r'\b(?:nay|mai|kia)\b',                                    # Từ đơn
        r'\b(?:này|tới|sau)\b',
    ]
    
    for pattern in time_removal_patterns:
        text = re.sub(pattern, ' ', text, flags=re.IGNORECASE)
    
    # Loại bỏ trigger words CHỈ Ở ĐẦU (không xóa ở giữa câu)
    text = re.sub(r'^\s*(?:nhắc\s+tôi|nhắc|hẹn)\s+', '', text, flags=re.IGNORECASE)
    
    # Dọn dẹp khoảng trắng thừa và dấu phẩy
    text = re.sub(r'\s+', ' ', text).strip()
    text = text.strip(',').strip()
    
    return text if text else None

# ====================================================================
# BƯỚC 4: PHÂN TÍCH THỜI GIAN (Time Parsing)
# ====================================================================

def parse_vietnamese_time(text: str) -> datetime:
    """
    Phân tích thời gian tiếng Việt thành datetime tuyệt đối
    Xử lý cả thời gian tương đối (mai, thứ 2 tới...)
    """
    if not text:
        return None
    
    now = datetime.now()
    base_date = now
    text_lower = text.lower()
    
    # 0. Xử lý THỜI GIAN TƯƠNG ĐỐI TỪ BÂY GIỜ (X phút nữa, X giờ nữa)
    # Pattern: "5 phút nữa", "2 giờ nữa", "1 tiếng nữa"
    relative_time_match = re.search(r'(\d+)\s*(?:phút|phut)\s*(?:nữa|nua)', text_lower)
    if relative_time_match:
        minutes = int(relative_time_match.group(1))
        return now + timedelta(minutes=minutes)
    
    relative_hour_match = re.search(r'(\d+)\s*(?:giờ|gio|tiếng|tieng)\s*(?:nữa|nua)', text_lower)
    if relative_hour_match:
        hours = int(relative_hour_match.group(1))
        return now + timedelta(hours=hours)
    
    # 1. Xử lý NGÀY TƯƠNG ĐỐI
    if 'ngày_mai' in text_lower or 'mai' in text_lower:
        base_date = now + timedelta(days=1)
    elif 'ngày_kia' in text_lower or 'kia' in text_lower:
        base_date = now + timedelta(days=2)
    elif 'hôm_nay' in text_lower or 'nay' in text_lower:
        base_date = now
    
    # 2. Xử lý THỨ TRONG TUẦN
    weekday_map = {
        'thứ_2': 0, 'thứ_3': 1, 'thứ_4': 2, 'thứ_5': 3,
        'thứ_6': 4, 'thứ_7': 5, 'chủ_nhật': 6
    }
    
    target_weekday = None
    for day_str, day_num in weekday_map.items():
        if day_str in text_lower:
            target_weekday = day_num
            break
    
    if target_weekday is not None:
        current_weekday = base_date.weekday()
        days_ahead = target_weekday - current_weekday
        
        # Xác định tuần này hay tuần sau
        # Pattern 1: "tuần sau", "tuần tới" - rõ ràng là tuần sau
        is_explicit_next_week = 'tuần_sau' in text_lower or 'tuần_tới' in text_lower
        
        # Pattern 2: "thứ X tới", "thứ X sau" - cũng là tuần sau
        # Lưu ý: phải kiểm tra "tới" đứng SAU thứ, không phải trước (tránh "tới công ty")
        has_toi_sau_modifier = bool(re.search(r'thứ_\d+\s+(tới|sau)', text_lower)) or \
                                bool(re.search(r'chủ_nhật\s+(tới|sau)', text_lower))
        
        if is_explicit_next_week or has_toi_sau_modifier:
            # Tuần sau: luôn +7 ngày (hoặc +14 nếu cùng thứ)
            if days_ahead <= 0:
                days_ahead += 7
            else:
                # Ví dụ: Hôm nay thứ 7, "thứ 2 tới" = thứ 2 tuần sau (không phải 2 ngày nữa)
                days_ahead += 7
        else:
            # Pattern 3: "thứ X này" - tuần này (nếu chưa qua), không tồn tại thì tuần sau
            # Pattern 4: Chỉ "thứ X" - mặc định tuần này nếu chưa qua, đã qua thì tuần sau
            if days_ahead < 0:
                # Thứ đó đã qua trong tuần này → sang tuần sau
                days_ahead += 7
            elif days_ahead == 0:
                # Cùng thứ (hôm nay): mặc định là tuần sau
                days_ahead = 7
            # else: days_ahead > 0 → giữ nguyên (tuần này)
        
        base_date = base_date + timedelta(days=days_ahead)
    
    # Xử lý "cuối tuần" (mặc định thứ 7)
    if 'cuối_tuần' in text_lower:
        current_weekday = base_date.weekday()
        days_ahead = 5 - current_weekday  # Thứ 7 = 5
        if days_ahead <= 0:
            days_ahead += 7
        base_date = base_date + timedelta(days=days_ahead)
    
    # 3. Xử lý GIỜ PHÚT
    hour, minute = None, 0
    
    # Pattern: 10h30, 10:30
    time_match = re.search(r'(\d{1,2})[h:](\d{1,2})', text_lower)
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2))
    else:
        # Pattern: 10h, 10 giờ
        time_match_simple = re.search(r'(\d{1,2})(?:h|giờ|gio)', text_lower)
        if time_match_simple:
            hour = int(time_match_simple.group(1))
            minute = 0
    
    # 4. Xử lý BUỔI TRONG NGÀY (hỗ trợ cả không dấu)
    # Ưu tiên: Phải điều chỉnh giờ TRƯỚC khi kiểm tra mặc định
    if hour is not None:
        # Điều chỉnh giờ theo buổi (nếu giờ <= 12)
        # Xử lý cả có dấu và không dấu
        if ('chiều' in text_lower or 'chieu' in text_lower) and hour <= 12 and hour != 12:
            hour += 12
        elif ('tối' in text_lower or 'toi' in text_lower) and hour < 12:
            hour += 12
    else:
        # Không có giờ cụ thể, dùng giờ mặc định theo buổi
        if 'sáng' in text_lower or 'sang' in text_lower:
            hour = 9
        elif 'trưa' in text_lower or 'trua' in text_lower:
            hour = 12
        elif 'chiều' in text_lower or 'chieu' in text_lower:
            hour = 14
        elif 'tối' in text_lower or 'toi' in text_lower:
            hour = 20
        else:
            # Không xác định được giờ
            return None
    
    # 5. Tạo datetime
    try:
        result = base_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
        return result
    except ValueError:
        return None

# ====================================================================
# BƯỚC 5: HỢP NHẤT & XỬ LÝ LỖI (Validation)
# ====================================================================

def parse_sentence(sentence: str) -> dict:
    """
    Hàm chính: Phân tích câu tiếng Việt thành dictionary
    
    Returns:
        {
            "event": str,
            "start_time": str (ISO),
            "end_time": str (ISO) hoặc None,
            "location": str hoặc None,
            "reminder_minutes": int
        }
        hoặc {"error": str} nếu có lỗi
    """
    if not sentence or len(sentence.strip()) < 3:
        return {"error": "Câu quá ngắn hoặc rỗng."}
    
    # Bước 1: Tiền xử lý
    text = preprocess(sentence)
    
    # Bước 2+3: Trích xuất entities
    entities = extract_entities(text)
    
    # Bước 3: Trích xuất tên sự kiện
    event_name = extract_event_name(text, entities)
    
    if not event_name:
        return {"error": "Không thể xác định tên sự kiện."}
    
    # Bước 4: Phân tích thời gian
    start_time_dt = parse_vietnamese_time(text)
    
    if not start_time_dt:
        return {"error": "Không thể xác định thời gian sự kiện."}
    
    start_time_iso = start_time_dt.isoformat()
    
    # Tính end_time nếu có duration
    end_time_iso = None
    if entities["duration_minutes"]:
        end_time_dt = start_time_dt + timedelta(minutes=entities["duration_minutes"])
        end_time_iso = end_time_dt.isoformat()
    
    # Bước 5: Hợp nhất kết quả
    return {
        "event": event_name,
        "start_time": start_time_iso,
        "end_time": end_time_iso,
        "location": entities["location"],
        "reminder_minutes": entities["reminder_minutes"]
    }

# ====================================================================
# TEST MODULE (Chạy trực tiếp file này để test)
# ====================================================================

if __name__ == "__main__":
    test_cases = [
        "Nhắc tôi họp nhóm lúc 10 giờ sáng mai ở phòng 302, nhắc trước 15 phút",
        "Đi cafe với bạn thứ hai tới lúc 8h tối",
        "Họp dự án trong 2 tiếng lúc 3h chiều nay, nhắc trước 1 giờ",
        "hop nhom 2h chieu thu 3 toi",
        "Đi lễ 8h sáng cn này",
    ]
    
    print("=" * 80)
    print("TEST MODULE NLP")
    print("=" * 80)
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n[Test {i}] {test}")
        result = parse_sentence(test)
        print(f"Result: {result}")
