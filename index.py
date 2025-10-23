from flask import Flask, request, jsonify
from src.grammar import Grammar
from src.closure_table import NFAState, DFAState, NFABuilder, DFABuilder
from src.parser import ParsingTable
from src.visualizer import visualize_nfa, visualize_dfa
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return 'hola'

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body provided"}), 400

    grammar_input = data.get('grammar', '')
    input_str = data.get('input', '')

    if not grammar_input.strip():
        return jsonify({"error": "Grammar is required"}), 400

    try:
        NFAState.ID_COUNTER = 0
        DFAState.ID_COUNTER = 0

        grammar = Grammar()
        grammar.load(grammar_input)
        grammar.compute_first_table()

        nfa_builder = NFABuilder(grammar)
        nfa_states = nfa_builder.build()

        initial_nfa_state_for_dfa = None
        for nfa_s in nfa_states:
            if (nfa_s.item.head == grammar.start_symbol and nfa_s.item.dot_pos == 0 and nfa_s.item.search_symbol == "$"):
                    initial_nfa_state_for_dfa = nfa_s
                    break

        if initial_nfa_state_for_dfa is None:
            return jsonify({"error": "Estado inicial del NFA no encontrado"}), 500
            
        dfa_builder = DFABuilder(grammar, initial_nfa_state_for_dfa)
        dfa_states = dfa_builder.build()

        parsing_table = ParsingTable(grammar)
        parsing_table.build(dfa_states)

        result = parsing_table.parse(input_str)

        nfa_image = visualize_nfa(nfa_states)
        dfa_image = visualize_dfa(dfa_states, grammar)

        response_data = {
            "grammar": grammar.to_json(),
            "nfa_states_count": len(nfa_states),
            "dfa_states_count": len(dfa_states),
            "dfa": [s.to_json() for s in dfa_states],
            "parsing_table": parsing_table.to_json(),
            "parse_result": result,
            "visualizations": {"nfa": nfa_image, "dfa": dfa_image}
        }

        return jsonify(response_data)
    
    except Exception as e:
        print("Error en /analyze: ", str(e))
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5002)