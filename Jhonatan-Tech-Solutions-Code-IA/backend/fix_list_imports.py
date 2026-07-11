import glob
import re

# Encontrar todos arquivos router
routers = glob.glob("app/routers/*.py")

for router_file in routers:
    with open(router_file, 'r') as f:
        content = f.read()
    
    # Verificar se precisa de List import
    if 'list[' in content:
        # Adicionar List ao import se não tiver
        if 'from typing import' in content:
            content = re.sub(
                r'from typing import ([^;\n]+)',
                lambda m: f"from typing import {m.group(1)}, List" if "List" not in m.group(1) else m.group(0),
                content
            )
        else:
            # Adicionar novo import
            content = "from typing import List\n" + content
        
        # Substituir list[ por List[
        content = re.sub(r'\blist\[', 'List[', content)
        
        with open(router_file, 'w') as f:
            f.write(content)
        
        print(f"FIXED: {router_file}")
    else:
        print(f"OK: {router_file}")

print("\nCompleted!")
