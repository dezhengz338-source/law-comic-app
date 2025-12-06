import streamlit as st
from openai import OpenAI
import json

# --- 页面配置 ---
st.set_page_config(page_title="漫画说法生成器", page_icon="⚖️", layout="wide")

# --- 侧边栏：配置区 ---
with st.sidebar:
    st.image("https://img.icons8.com/color/96/panda.png", width=80)
    st.title("漫画说法 V1.0")
    st.markdown("---")
    api_key = st.text_input("请输入 OpenAI API Key", type="password", help="需要自备 GPT-4 的 Key 才能运行哦")
    st.markdown("---")
    st.info("💡 核心角色：\n\n🐼 法条熊猫 (律师)\n🐶 懵懂柴犬 (当事人)")

# --- 核心提示词系统 (Prompt Engineering) ---
SYSTEM_PROMPT = """
你是一个专业的法律漫画编剧。你需要将用户的法律问题转化为【四格漫画脚本】。
角色设定：
1. A (律师): Anthropomorphic PANDA in black suit, red tie, glasses. Professional.
2. B (当事人): Anthropomorphic SHIBA INU dog in yellow hoodie. Crying or confused.
3. 风格: Flat vector illustration, thick lines, simple background.

输出格式必须是纯 JSON，包含 4 个元素，每个元素包含：
- "panel_id": 数字
- "visual_prompt": 英文画面描述（直接用于 DALL-E 3，包含角色外貌和动作）
- "dialogue": 中文对话内容（包含角色名）
"""

# --- 主界面 ---
st.header("⚖️ 漫画说法：法律科普自动生成器")
st.markdown("####让 AI 帮你把复杂的法律变成有趣的漫画")

# 输入区
user_input = st.text_area("输入法律话题", height=100, placeholder="例如：朋友借钱不还，只有微信聊天记录，能赢官司吗？")
generate_btn = st.button("开始制作漫画 ✨", type="primary", use_container_width=True)

# --- 逻辑处理 ---
if generate_btn:
    if not api_key:
        st.error("❌ 请先在左侧侧边栏输入 OpenAI API Key")
    elif not user_input:
        st.warning("⚠️ 请输入法律话题")
    else:
        client = OpenAI(api_key=api_key)
        
        # 1. 生成剧本
        with st.status("🤖 正在构思剧本...", expanded=True) as status:
            st.write("正在咨询法条熊猫...")
            try:
                response = client.chat.completions.create(
                    model="gpt-4o", # 建议使用 GPT-4o 效果最好
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": f"主题：{user_input}"}
                    ],
                    response_format={"type": "json_object"}
                )
                script_data = json.loads(response.choices[0].message.content)
                panels = script_data.get('panels', script_data.get('content', [])) # 兼容性处理
                if isinstance(panels, dict): panels = [panels] # 再次兜底
                
                st.write("✅ 剧本构思完成！")
                
                # 2. 生成图片并展示
                st.write("🎨 正在绘制分镜 (调用 DALL-E 3)...")
                
                # 创建 2x2 的布局
                col1, col2 = st.columns(2)
                col3, col4 = st.columns(2)
                cols = [col1, col2, col3, col4]
                
                for i, panel in enumerate(panels):
                    if i < 4:
                        with cols[i]:
                            st.markdown(f"#### 第 {i+1} 格")
                            # 调用绘图 API
                            img_response = client.images.generate(
                                model="dall-e-3",
                                prompt=f"Flat vector art, comic style. {panel['visual_prompt']}",
                                size="1024x1024",
                                quality="standard",
                                n=1,
                            )
                            image_url = img_response.data[0].url
                            
                            st.image(image_url, use_column_width=True)
                            st.info(f"🗣️ {panel['dialogue']}")
                
                status.update(label="🎉 漫画制作完成！", state="complete", expanded=False)
                st.balloons()
                
            except Exception as e:
                st.error(f"发生错误: {e}")
