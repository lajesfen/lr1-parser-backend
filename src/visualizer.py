import graphviz
import base64
from src.closure_table import NFAState
from src.grammar import Grammar


def visualize_nfa(nfa_states: list, filename="nfa_graph"):
    dot = graphviz.Digraph(comment='AFN para Items LR(1)')
    dot.attr(rankdir='LR', size='15,15')
    dot.attr('node', shape='box')

    # Nodos
    for state in nfa_states:
        node_id = str(state.id)
        node_label = str(state.item)
        dot.node(node_id, label=node_label)

    # Aristas
    for state in nfa_states:
        source_id = str(state.id)
        # Transiciones por símbolo
        for symbol, target_state in state.transitions.items():
            target_id = str(target_state.id)
            dot.edge(source_id, target_id, label=symbol)
        # Transiciones ε
        for target_state in state.epsilon_transitions:
            target_id = str(target_state.id)
            dot.edge(source_id, target_id, label='ε', style='dotted')

    # Render → base64
    try:
        png_bytes = dot.pipe(format='png')
        base64_image = base64.b64encode(png_bytes).decode('utf-8')
        data_uri = f"data:image/png;base64,{base64_image}"
        print(f"Grafo del AFN generado en base64 ({len(data_uri)} caracteres)")
        return data_uri
    except Exception as e:
        print("Error al renderizar el grafo. Asegúrate de que Graphviz esté instalado y en el PATH del sistema.")
        print(f"Error: {e}")
        return None


def visualize_dfa(dfa_states: list, grammar: Grammar, filename="dfa_graph"):
    dot = graphviz.Digraph(comment='AFD para Items LR(1)')
    dot.attr(rankdir='LR', size='25,25')
    dot.attr('node', shape='box', style='rounded')

    # Nodos: etiqueta = items LR(1); estado 0 resaltado
    for state in sorted(dfa_states, key=lambda s: s.id):
        node_id = str(state.id)
        label_items = [str(item) for item in sorted(list(state.items), key=str)]
        full_label = "\n".join(label_items)
        if state.id == 0:
            dot.node(node_id, label=full_label, style='filled', fillcolor='lightgrey')
        else:
            dot.node(node_id, label=full_label)

    # Aristas por símbolo
    for state in sorted(dfa_states, key=lambda s: s.id):
        source_id = str(state.id)
        for symbol, target_state in sorted(state.transitions.items()):
            target_id = str(target_state.id)
            dot.edge(source_id, target_id, label=symbol)

    # Render → base64
    try:
        png_bytes = dot.pipe(format='png')
        base64_image = base64.b64encode(png_bytes).decode('utf-8')
        data_uri = f"data:image/png;base64,{base64_image}"
        print(f"Grafo del AFD (simplificado) generado en base64 ({len(data_uri)} caracteres)")
        return data_uri
    except Exception as e:
        print(f"Error al renderizar el grafo del AFD: {e}")
        return None