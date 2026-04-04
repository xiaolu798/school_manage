import os
import torch
from transformers import BertTokenizer, BertForSequenceClassification

# 1. 准确定位模型文件夹路径
current_dir = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(current_dir, 'my_audit_model')

# 定义内部私有变量，初始化为 None
_tokenizer = None
_model = None


def _load_model():
    """内部函数：执行真正的模型加载逻辑"""
    global _tokenizer, _model
    if _model is None:
        try:
            print(f">>> 正在从 {MODEL_DIR} 首次加载 AI 推理引擎...")
            _tokenizer = BertTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
            _model = BertForSequenceClassification.from_pretrained(MODEL_DIR, local_files_only=True)
            _model.to("cpu")  # 强制使用 CPU，确保 Django 环境稳定
            _model.eval()
            print(">>> AI 引擎加载成功！")
        except Exception as e:
            print(f">>> AI 引擎加载失败，请检查模型文件：{e}")
            raise e


def get_ai_audit_result(reason_text):
    """
    输入：申请理由
    输出：字典 {'label': 0/1, 'msg': 'xxx'}
    """
    # 触发延迟加载
    if _model is None:
        _load_model()

    if not reason_text or not reason_text.strip():
        return {'label': 0, 'msg': '申请理由不能为空'}

    # 编码转换
    inputs = _tokenizer(reason_text, return_tensors="pt", truncation=True, max_length=64, padding=True)

    # 模型推理
    with torch.no_grad():
        outputs = _model(**inputs)
        # 获取得分最高的索引
        prediction = torch.argmax(outputs.logits, dim=-1).item()

    # 结果映射
    if prediction == 1:
        return {'label': 1, 'msg': 'AI 建议通过'}
    else:
        return {'label': 0, 'msg': 'AI 建议驳回（理由不充分）'}
