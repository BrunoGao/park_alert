"""
LLM routes - AI explanation and analysis
"""
from fastapi import APIRouter, HTTPException
from loguru import logger
from typing import Dict

from app.schemas import (
    ExplainEventRequest,
    ExplainEventResponse,
    SummaryRequest,
    SummaryResponse,
    QARequest,
    QAResponse
)
from app.claude_client import claude_client

router = APIRouter(prefix="/llm", tags=["llm"])


# Event type names in Chinese
EVENT_TYPE_NAMES: Dict[str, str] = {
    "SMOKING": "吸烟",
    "FALL": "跌倒",
    "SMOKE": "烟雾",
    "FIRE": "火焰",
    "TRASH": "垃圾",
    "FIGHT": "打架"
}


@router.post("/explain-event", response_model=ExplainEventResponse)
async def explain_event(request: ExplainEventRequest):
    """
    Generate natural language explanation for an event

    Args:
        request: Event data and preferences

    Returns:
        Explanation, suggestion, and severity assessment
    """
    try:
        event = request.event
        event_type_cn = EVENT_TYPE_NAMES.get(event.event_type, event.event_type)

        # Build system prompt
        system_prompt = """你是一个专业的园区安全管理AI助手。你的任务是分析视频AI检测到的告警事件，并为管理人员提供：
1. 清晰的事件解释
2. 具体的处理建议
3. 事件严重程度评估

请用专业、简洁的语言回答，重点突出关键信息。"""

        # Build user message with event details
        event_info = claude_client.format_event_for_prompt(event.model_dump())

        user_message = f"""请分析以下告警事件：

{event_info}

请提供：
1. 事件解释（简要描述发生了什么）
2. 处理建议（管理人员应该采取什么行动）
3. 严重程度（高/中/低）

请以JSON格式回答，包含以下字段：
- explanation: 事件解释
- suggestion: 处理建议
- severity: 严重程度（HIGH/MEDIUM/LOW）"""

        # Call Claude
        messages = [{"role": "user", "content": user_message}]

        response_text = claude_client.call_claude(
            messages=messages,
            system=system_prompt,
            max_tokens=512,
            temperature=0.5
        )

        # Parse response
        # Try to extract JSON from response
        import json
        import re

        # Find JSON block in response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group())
            return ExplainEventResponse(
                explanation=parsed.get("explanation", response_text),
                suggestion=parsed.get("suggestion", "请根据实际情况处理"),
                severity=parsed.get("severity", "MEDIUM")
            )
        else:
            # Fallback: use the whole response as explanation
            return ExplainEventResponse(
                explanation=response_text,
                suggestion="请派遣工作人员前往现场核实情况",
                severity="MEDIUM"
            )

    except Exception as e:
        logger.error(f"Failed to explain event: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summary", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    """
    Generate summary and insights from multiple events

    Args:
        request: Events list and time range

    Returns:
        Summary, insights, and statistics
    """
    try:
        system_prompt = """你是一个专业的园区安全管理AI助手。你的任务是分析一段时间内的多个告警事件，生成：
1. 总体情况摘要
2. 关键洞察和趋势
3. 管理建议

请用专业、条理清晰的语言回答。"""

        # Build event list summary
        events_summary = []
        event_type_counts = {}

        for event in request.events:
            event_type = event.event_type
            event_type_counts[event_type] = event_type_counts.get(event_type, 0) + 1

            event_type_cn = EVENT_TYPE_NAMES.get(event_type, event_type)
            location = event.location.get('area_name', '未知位置') if event.location else '未知位置'
            events_summary.append(
                f"- {event.timestamp}: {event_type_cn}告警于{location}"
            )

        # Build user message
        user_message = f"""请分析以下时间段的告警事件：

时间范围: {request.time_range.get('from')} 至 {request.time_range.get('to')}

事件统计:
{chr(10).join([f"- {EVENT_TYPE_NAMES.get(et, et)}: {count}次" for et, count in event_type_counts.items()])}

详细事件列表:
{chr(10).join(events_summary[:20])}  # 限制最多20条

请提供：
1. summary: 总体情况摘要（2-3句话）
2. insights: 关键洞察和发现（列表，每项一句话）
3. statistics: 统计分析（包含总数、最常见类型等）

请以JSON格式回答。"""

        # Call Claude
        messages = [{"role": "user", "content": user_message}]

        response_text = claude_client.call_claude(
            messages=messages,
            system=system_prompt,
            max_tokens=1024,
            temperature=0.5
        )

        # Parse response
        import json
        import re

        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group())
            return SummaryResponse(
                summary=parsed.get("summary", response_text),
                insights=parsed.get("insights", []),
                statistics=parsed.get("statistics", {"total": len(request.events)})
            )
        else:
            # Fallback
            return SummaryResponse(
                summary=response_text,
                insights=["请查看详细事件列表了解更多信息"],
                statistics={"total": len(request.events), "types": event_type_counts}
            )

    except Exception as e:
        logger.error(f"Failed to generate summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/qa", response_model=QAResponse)
async def qa_assistant(request: QARequest):
    """
    Natural language Q&A assistant

    Args:
        request: User query

    Returns:
        Answer and optional data
    """
    try:
        system_prompt = """你是一个专业的园区安全管理AI助手。用户会向你提出关于园区安全监控的问题。
你可以帮助用户：
1. 理解告警事件
2. 提供安全管理建议
3. 解答监控系统相关问题

请用专业、友好的语言回答。"""

        # Build user message
        user_message = request.query

        # Call Claude
        messages = [{"role": "user", "content": user_message}]

        response_text = claude_client.call_claude(
            messages=messages,
            system=system_prompt,
            max_tokens=512,
            temperature=0.7
        )

        return QAResponse(
            answer=response_text,
            data=None,
            confidence=0.8
        )

    except Exception as e:
        logger.error(f"Failed to answer query: {e}")
        raise HTTPException(status_code=500, detail=str(e))
