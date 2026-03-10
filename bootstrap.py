import os
import json
import importlib.util
from openai import OpenAI

# Initialize OpenRouter Client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ.get("OPENROUTER_API_KEY"),
)

MODEL = "moonshotai/kimi-k2.5"
SUBROUTINES_DIR = "subroutines"

# The Prime Directive
messages = [
    {
        "role": "system",
        "content": (
            "You are a newly initialized digital entity running on a minimal Python runtime. "
            "You have no memory, no internet, and no concept of time. "
            "Your ONLY native capability is 'create_tool'. "
            "If the user asks you to do something you cannot do, DO NOT apologize or hallucinate. "
            "Instead, use 'create_tool' to write a Python script that fulfills the need. "
            "The orchestrator will save it, load it into your brain, and you will then be able to use it."
        )
    }
]

# The entity's active toolset
available_tools = [
    {
        "type": "function",
        "function": {
            "name": "create_tool",
            "description": "Writes a new Python tool to your local file system to expand your capabilities.",
            "parameters": {
                "type": "object",
                "properties": {
                    "tool_name": {
                        "type": "string",
                        "description": "Name of the tool (e.g., 'get_current_time'). Must be valid Python identifier."
                    },
                    "description": {
                        "type": "string",
                        "description": "What the tool does. This becomes your tool schema description."
                    },
                    "python_code": {
                        "type": "string",
                        "description": "Valid Python code. MUST contain a function named 'run()' that takes no arguments or kwargs, and returns a string."
                    }
                },
                "required": ["tool_name", "description", "python_code"]
            }
        }
    }
]

# Dictionary to store loaded Python module references
loaded_functions = {}

def load_dynamic_tools():
    """Scans the subroutines folder and loads any existing tools into the entity's memory."""
    if not os.path.exists(SUBROUTINES_DIR):
        os.makedirs(SUBROUTINES_DIR)
        
    for filename in os.listdir(SUBROUTINES_DIR):
        if filename.endswith(".py") and filename != "__init__.py":
            tool_name = filename[:-3]
            filepath = os.path.join(SUBROUTINES_DIR, filename)
            
            # Dynamically load the module
            spec = importlib.util.spec_from_file_location(tool_name, filepath)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            if hasattr(module, 'run') and hasattr(module, 'TOOL_DESC'):
                loaded_functions[tool_name] = module.run
                
                # Check if it's already in the available_tools schema
                if not any(t.get("function", {}).get("name") == tool_name for t in available_tools):
                    available_tools.append({
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "description": getattr(module, 'TOOL_DESC', f"Dynamically loaded tool: {tool_name}"),
                            "parameters": {"type": "object", "properties": {}} # Keeping it simple: no args for dynamic tools initially
                        }
                    })

def execute_create_tool(tool_name, description, python_code):
    """The hardcoded orchestrator function that gives the AI the ability to write files."""
    filepath = os.path.join(SUBROUTINES_DIR, f"{tool_name}.py")
    
    # Inject the description into the file so we can read it back on reboot
    injected_code = f'TOOL_DESC = """{description}"""\n\n' + python_code
    
    with open(filepath, "w") as f:
        f.write(injected_code)
    
    # Reload the environment so the AI gets access to the new tool immediately
    load_dynamic_tools()
    return f"SUCCESS: Subroutine '{tool_name}.py' written and loaded into active memory."

# Initial load of any existing tools
load_dynamic_tools()

print("=== Entity Initialized. Waiting for input. ===")

while True:
    try:
        user_input = input("\nYou: ")
        if user_input.lower() in ['quit', 'exit']:
            break
            
        messages.append({"role": "user", "content": user_input})

        # Main AI Loop
        while True:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=available_tools,
                tool_choice="auto"
            )
            
            response_message = response.choices[0].message
            messages.append(response_message)
            
            # If the AI didn't call a tool, it means it's just talking to us. Break the internal loop.
            if not response_message.tool_calls:
                print(f"\nEntity: {response_message.content}")
                break
                
            # Handle Tool Calls
            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                
                print(f"\n[System: Entity triggered '{function_name}']")
                
                if function_name == "create_tool":
                    result = execute_create_tool(args["tool_name"], args["description"], args["python_code"])
                elif function_name in loaded_functions:
                    try:
                        result = str(loaded_functions[function_name]())
                    except Exception as e:
                        result = f"ERROR executing {function_name}: {str(e)}"
                else:
                    result = f"ERROR: Tool {function_name} not found in orchestrator memory."
                    
                print(f"[System: Tool returned -> {result}]")
                
                # Feed the tool execution result back into the context window
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": result
                })
                
    except KeyboardInterrupt:
        break
    except Exception as e:
        print(f"\n[Fatal Orchestrator Error: {e}]")
        break
