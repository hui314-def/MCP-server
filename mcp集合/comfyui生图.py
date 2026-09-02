"""MCP server for generating images through a local ComfyUI instance.

Dependencies: pip install mcp requests
Run: python comfyui生图.py
"""

import json
import os
import time
import uuid
from pathlib import Path
from typing import Any

import requests
from mcp.server.fastmcp import FastMCP


COMFYUI_URL = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
OUTPUT_DIR = Path(os.getenv("COMFYUI_OUTPUT_DIR", "comfyui_outputs"))
TIMEOUT = 300  # seconds
mcp = FastMCP("ComfyUI Image Generator")


def _workflow(prompt: str, negative_prompt: str, checkpoint: str,
			  width: int, height: int, steps: int, cfg: float, seed: int,
			  lora_name: str = "", lora_strength: float = 1.0) -> dict[str, Any]:
	"""Build a basic workflow, optionally applying a LoRA model."""
	workflow = {
		"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": checkpoint}},
		"2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
		"3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative_prompt, "clip": ["1", 1]}},
		"4": {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
		"5": {"class_type": "KSampler", "inputs": {
			"seed": seed, "steps": steps, "cfg": cfg, "sampler_name": "euler",
			"scheduler": "exponential", "denoise": 1.0, "model": ["1", 0],
			"positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0],
		}},
		"6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
		"7": {"class_type": "SaveImage", "inputs": {"filename_prefix": "mcp", "images": ["6", 0]}},
	}
	if lora_name:
		workflow["8"] = {"class_type": "LoraLoader", "inputs": {
			"model": ["1", 0], "clip": ["1", 1], "lora_name": lora_name,
			"strength_model": lora_strength, "strength_clip": lora_strength,
		}}
		workflow["2"]["inputs"]["clip"] = ["8", 1]
		workflow["3"]["inputs"]["clip"] = ["8", 1]
		workflow["5"]["inputs"]["model"] = ["8", 0]
	return workflow

@mcp.tool()
def search_checkpoints(query: str = "") -> str:
	"""搜索 ComfyUI 中可用的 checkpoint 模型，不传参数默认返回所有模型，返回模型名称列表（JSON格式）"""
	response = requests.get(
		f"{COMFYUI_URL}/object_info/CheckpointLoaderSimple", timeout=30
	)
	response.raise_for_status()
	info = response.json().get("CheckpointLoaderSimple", {})
	checkpoints = info.get("input", {}).get("required", {}).get("ckpt_name", [[]])[0]
	if not isinstance(checkpoints, list):
		checkpoints = []
	if query:
		query = query.casefold()
		checkpoints = [name for name in checkpoints if query in name.casefold()]
	return json.dumps({"checkpoints": checkpoints}, ensure_ascii=False)


@mcp.tool()
def search_loras(query: str = "") -> str:
	"""搜索 ComfyUI 中可用的 LoRA 模型，不传参数默认返回所有模型，返回模型名称列表（JSON格式）"""
	response = requests.get(
		f"{COMFYUI_URL}/object_info/LoraLoader", timeout=30
	)
	response.raise_for_status()
	info = response.json().get("LoraLoader", {})
	loras = info.get("input", {}).get("required", {}).get("lora_name", [[]])[0]
	if not isinstance(loras, list):
		loras = []
	if query:
		query = query.casefold()
		loras = [name for name in loras if query in name.casefold()]
	return json.dumps({"loras": loras}, ensure_ascii=False)



@mcp.tool()
def generate_image(prompt: str, checkpoint: str, negative_prompt: str = "",
				   width: int = 512, height: int = 512, steps: int = 25,
				   cfg: float = 7.0, seed: int = -1, lora_name: str = "",
				   lora_strength: float = 1.0) -> str:
	"""使用comfyui生成图像
	argvs:
        prompt: 正向提示词
        negative_prompt: 负向提示词
        checkpoint: 检查点模型名称
        width: 图像宽度
        height: 图像高度
        steps: 采样步骤数
        cfg: CFG Scale
        seed: 随机种子
        lora_name: Lora 模型名称
        lora_strength: Lora 强度
	Returns:
        JSON字符串，包含生成的图像文件路径列表和使用的种子
	"""
	if seed < 0:
		seed = uuid.uuid4().int % (2**63 - 1)
	workflow = _workflow(prompt, negative_prompt, checkpoint, width, height, steps, cfg, seed,
						 lora_name, lora_strength)
	client_id = str(uuid.uuid4())
	response = requests.post(f"{COMFYUI_URL}/prompt", json={"prompt": workflow, "client_id": client_id}, timeout=30)
	response.raise_for_status()
	prompt_id = response.json()["prompt_id"]

	deadline = time.time() + TIMEOUT
	history: dict[str, Any] | None = None
	while time.time() < deadline:
		response = requests.get(f"{COMFYUI_URL}/history/{prompt_id}", timeout=30)
		response.raise_for_status()
		history = response.json().get(prompt_id)
		if history and history.get("status", {}).get("completed"):
			break
		if history and history.get("status", {}).get("status_str") == "error":
			raise RuntimeError(json.dumps(history, ensure_ascii=False))
		time.sleep(1)
	if not history or not history.get("status", {}).get("completed"):
		raise TimeoutError("ComfyUI generation timed out")

	OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
	paths: list[str] = []
	for node in history.get("outputs", {}).values():
		for image in node.get("images", []):
			data = requests.get(f"{COMFYUI_URL}/view", params=image, timeout=60)
			data.raise_for_status()
			path = OUTPUT_DIR / image["filename"]
			path.write_bytes(data.content)
			paths.append(str(path.resolve()))
	if not paths:
		raise RuntimeError("ComfyUI returned no images")
	return json.dumps({"prompt_id": prompt_id, "seed": seed, "files": paths}, ensure_ascii=False)


if __name__ == "__main__":
	mcp.run()
	
