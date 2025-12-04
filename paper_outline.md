# **15–Page Paper Outline: Self-Directed Learning Project Comparing AI Systems**

## **1. Introduction (1–1.5 pages)**

- **Purpose of the paper**
    - Explain that the project explores different AI models, compares their performance, and evaluates your learning process.
- **Context of the self-directed learning course**
    - Why you chose AI as your focus.
    - Personal goals at the start of the course (ex: understanding ML concepts, testing AI behavior, building an engine).
- **Overview of your experiments**
    - Mention checkers AI, chess engine project, comparisons between commercial AIs like ChatGPT, Claude, Gemini, etc.
- **Thesis statement**
    - "Through building and testing several AI systems, I developed skills in experimentation, evaluation, and self-directed learning while discovering key insights about AI decision-making, limitations, and design."

---

## **2. First Decisions: Choosing the Project Direction (1–2 pages)**

### **2.1 Why Compare AI Code Generation Tools?**
- Initial curiosity about differences between AI assistants
- Decision to test them on identical tasks rather than just using one
- The value of comparative analysis for understanding AI capabilities

### **2.3 Selecting Which AI Systems to Test**
- Why ChatGPT, Deepseek, Gemini, and Cursor?
    - Different training data and architectures
    - Different strengths (some better at logic, others at code structure)
    - Accessibility and availability
- Decision to test each AI separately (not collaborative)
    - Wanting to see individual capabilities
    - Avoiding contamination between systems

### **2.2 Choosing Checkers as the First Project**
- Why checkers before chess?
    - Simpler game rules → easier to verify correctness
    - Smaller game tree → faster to test and debug
    - Good starting point for understanding minimax and evaluation functions
    - Less complex than chess but still requires strategic thinking
- Decision to use the same prompt for all AIs
    - Ensuring fair comparison
    - Testing how different AIs interpret identical instructions
    - Documenting the exact prompt used (from README.md)



### **2.4 Deciding on Evaluation Criteria**
- The 7-point evaluation system you developed:
    1. User interface quality and ease of play
    2. Code documentation and commenting (including inline comments, debugging statements, and code explanations)
    3. Functionality and bug-free execution (does the code run correctly, handle edge cases, follow game rules)
    4. Time to complete the task (how long the AI took to generate working code)
    5. Code structure and organization (modularity, method length, overall code length, readability)
    6. Success rate (first-try vs. fixing errors - how many iterations needed to get working code)
    7. Skill/Performance (for checkers: general AI playing strength; for chess: tournament performance ranking)
- Why these metrics matter
- How you standardized evaluation across all implementations
- Note: Some overlap between criteria #2 and #3 (documentation clarity vs. functionality), but kept separate to evaluate both code quality and correctness

### **2.5 Project Structure Decisions**
- Creating separate directories (`checkers/`, `chess/`)
- Naming convention: `checkers_chatgpt.py`, `checkers_cursor.py`, etc.
- Decision to create tournament scripts (`checkers_tournament.py`, `chess_tournament.py`)
    - Wanting to see engines compete directly
    - Building adapter classes to handle different interfaces
    - Round-robin tournament format

### **2.6 Documentation Strategy**
- Creating markdown files for each AI's performance
- Recording timing data (e.g., "Took 11:16" for Cursor checkers)
- Keeping detailed notes on strengths and weaknesses
- Decision to document as you go vs. at the end

---

## **3. Course Framework & Self-Directed Learning Approach (1–2 pages)**

- **How the course structured your independence**
    - Goal-setting
    - Weekly progress reflections
    - Balancing exploration vs structure
- **Skills you learned**
    - Time management
    - Research techniques
    - Documentation of experiments
- **Challenges of self-directed learning**
    - Lack of predefined instructions
    - Needing to troubleshoot alone
    - Deciding when to move from checkers to chess
    - Handling different code interfaces when building tournaments
- **How you adapted**
    - Finding online resources
    - Iterative experimentation
    - Learning through failure
    - Building adapter classes to solve interface incompatibilities

---

## **4. Checkers AI Experiment (2–3 pages)**

Break this into subsections to expand naturally.

### **4.1 Why Start with Checkers**

- Simpler game tree
- Easier to debug
- Good first test of minimax and evaluation functions
- Reference to your actual implementations: `checker_chatgpt.py`, `checkers_cursor.py`, `checkers_deepseek.py`, `checkers_gemini.py`

### **4.2 How You Built or Used the Checkers AI**

- Tools/software/libraries used by each AI
- Settings you changed
- Depth levels used
- Different approaches each AI took:
    - ChatGPT's approach (functions-based)
    - Cursor's approach (CheckersGame class with integer constants)
    - Deepseek's approach (CheckersGame with 'B'/'R' representation)
    - Gemini's approach (Board class with Piece objects)

### **4.3 Experiments You Ran**

- Letting different AIs play each other via `checkers_tournament.py`
- Changing search depth
- Changing evaluation weights
- Round-robin tournament format (5 rounds per pair)
- Testing each engine as both black and red

### **4.4 Results**

- Win/loss data from tournaments
- Observed patterns in gameplay
- When the AI made mistakes
- Performance differences between engines
- Reference to your documentation files (`cursor.md`, `chatgpt.md`, `deepseek.md`, `gemini.md`)
- Specific timing data (e.g., Cursor took 11:16 for checkers)
- Code quality differences (e.g., Cursor's 750 lines vs. others)

### **4.5 Interface Challenges and Solutions**

- Each AI used different board representations
- Building `EngineAdapter` classes in `checkers_tournament.py`
- Converting between formats:
    - ChatGPT: 'b', 'B', 'r', 'R', '.', None
    - Cursor: 1=BLACK, 2=WHITE, 3=BLACK_KING, 4=WHITE_KING
    - Deepseek: 'B', 'R', None
    - Gemini: Piece objects with color and king attributes
- The complexity of making incompatible systems work together

### **4.6 What You Learned From the Checkers Phase**

- Basics of search algorithms
- How complexity scales
- How evaluation functions affect behavior
- The importance of standardized interfaces
- How different coding styles affect maintainability
- Debugging strategies when working with multiple codebases

---

## **5. Chess Engine Project (3–4 pages)**

### **5.1 Motivation to Move From Checkers to Chess**

- Higher complexity → better test of AI
- More nuanced evaluation required
- Testing if patterns from checkers would hold
- Wanting to see how AIs handle more complex game rules

### **5.2 Building the Engine**

- Coding challenges
- Evaluation function components (material, mobility, king safety, piece-square tables)
- Search depth limitations
- Performance trade-offs (time vs accuracy)
- Different implementations:
    - `chess_chatgpt.py`: Board class with AIPlayer
    - `chess_cursor.py`: Board with Piece objects, ChessAI class
    - `chess_deepseek.py`: ChessGame class with ChessAI
    - `chess_gemini.py`: BareMinimumChessGame using python-chess

### **5.3 Testing Your Engine**

- Engine vs engine via `chess_tournament.py`
- Engine vs human
- Different depth settings
- Sample positions you tested
- Using python-chess library as the game arbiter
- Round-robin tournament with 5 rounds

### **5.4 Interface Adaptation Challenges**

- Even more complex than checkers due to chess rules
- Handling castling, en passant, promotion
- Converting between python-chess format and each engine's format
- Different coordinate systems (some use row 0=rank 8, others row 0=rank 1)
- Building adapters in `chess_tournament.py`:
    - `ChatGPTAdapter`: Converts python-chess to ChatGPT's Board format
    - `CursorAdapter`: Converts to Cursor's Board with Piece objects
    - `DeepseekAdapter`: Converts to Deepseek's ChessGame format
    - `GeminiAdapter`: Already uses python-chess, so simpler!

### **5.5 Comparing Your Engine to Professional AIs**

- Stockfish, Lc0, or other engines (if you tested against them)
- What they did differently (NNs, optimized search, massive training)
- Performance gaps and why they exist

### **5.6 Results and Observations**

- Tournament results from `chess_tournament.py`
- Performance metrics from your documentation files
- Code quality differences (e.g., Cursor's chess took 1:52, scored 10/10 on UI)
- Bug encounters (e.g., Cursor had an uncommented line that needed fixing)
- Which AI produced the most robust implementation

### **5.7 Insights From the Chess Project**

- Scaling difficulty with complexity
- The importance of heuristics
- Practical limitations of hand-built AIs
- How different AIs handle complex rule sets
- The value of using established libraries (python-chess) vs. building from scratch

---

## **6. Comparing Commercial AI Models (ChatGPT, Claude, Gemini, etc.) (2–3 pages)**

### **6.1 Why Compare Large Language Models?**

- Different training data
- Different strengths (logic, creativity, reasoning)
- Understanding which AI is best for which tasks
- Your specific focus: code generation quality

### **6.2 The Experiments You Conducted**

- Problem-solving tasks (implementing checkers and chess)
- Coding tasks (same prompt to all AIs)
- Logic puzzles (game rule implementation)
- Explaining game strategies
- Asking them to suggest evaluation functions
- Testing their ability to follow detailed specifications

### **6.3 Results from Your Documentation**

- **Checkers Results** (from your .md files):
    - Cursor: 11:16 time, 9/10 UI, 9/10 documentation, 10/10 functionality, 8/10 structure, 10/10 first-try
    - Reference specific scores from `cursor.md`, `chatgpt.md`, `deepseek.md`, `gemini.md`
- **Chess Results**:
    - Cursor: 1:52 time, 10/10 UI, 8/10 documentation, 6/10 functionality (bug), 10/10 speed, 8/10 structure, 10/10 first-try
    - Compare timing, code quality, bug rates across all AIs
- Which model reasoned best?
- Which produced the fewest mistakes?
- Differences in clarity and reliability
- Code length differences (e.g., Cursor's 750 lines for checkers)

### **6.4 Tournament Performance**

- Results from `checkers_tournament.py` and `chess_tournament.py`
- Win/loss records for each engine
- Which AI's engine performed best in head-to-head competition
- Whether code quality correlated with gameplay performance

### **6.5 What the Comparisons Taught You**

- LLMs reason differently from game-tree AIs
- They simulate reasoning rather than compute it deterministically
- Strengths in explanation vs weaknesses in strict logic
- Code generation quality varies significantly
- Some AIs better at structure, others at functionality
- The importance of prompt engineering
- How different AIs handle edge cases and bugs

---

## **7. Building Tournament Infrastructure (1–2 pages)**

### **7.1 Why Create Tournament Scripts?**

- Wanting objective performance comparisons
- Testing engines in controlled environments
- Eliminating human bias from evaluations

### **7.2 Design Decisions for `checkers_tournament.py`**

- Creating `EngineAdapter` base class
- Handling different board representations
- Building conversion functions (`_normalize_board`, `_board_to_cursor`, etc.)
- Implementing round-robin format
- Tracking wins, losses, draws
- Suppressing output during games for cleaner results

### **7.3 Design Decisions for `chess_tournament.py`**

- Using python-chess as the game arbiter
- Converting between python-chess and each engine's format
- Handling special moves (castling, en passant, promotion)
- Coordinate system conversions
- Error handling when engines fail to provide legal moves

### **7.4 Challenges Encountered**

- Interface incompatibilities
- Different move representations
- Handling errors gracefully
- Performance optimization (suppressing output, disabling sleep)
- Ensuring fair play (each pair plays as both colors)

### **7.5 What You Learned**

- The importance of standardized interfaces
- Adapter pattern in practice
- How to make incompatible systems work together
- Testing and validation strategies

---

## **8. What I would have done with more time (1-2 pages)**

### **8.1 Additional Experiments**

- Testing against professional engines (Stockfish, etc.)
- Implementing your own engine from scratch
- Comparing different search algorithms
- Testing different evaluation functions
- Running longer tournaments with more rounds

### **8.2 Code Improvements**

- Refactoring for better code reuse
- Creating a unified interface standard
- Better error handling and logging
- Performance optimizations
- Adding more evaluation metrics

### **8.3 Analysis Deepening**

- Statistical analysis of tournament results
- Code complexity metrics
- Performance profiling
- Detailed bug analysis
- Comparative code review

### **8.4 Extensions**

- Adding more games (Go, Connect Four, etc.)
- Testing more AI systems
- Creating a web interface for tournaments
- Building a database of game positions
- Machine learning approaches to evaluation functions

---

## **9. What I Learned About AI from All Phases (1–1.5 pages)**

- Differences between symbolic search (checkers/chess engines) and statistical models (LLMs)
- Importance of evaluation functions
- How depth vs computation power affects performance
- Tradeoffs between accuracy and speed
- How different AI architectures produce different code styles
- The role of training data in code generation quality
- Limitations of current AI code generation
- When to trust AI-generated code vs. when to verify manually

---

## **10. What I Learned About Myself & the Learning Process (1–2 pages)**

- Growth in independent learning
- Problem-solving under uncertainty
- How self-directed structure changed your work habits
- Developing more confidence in experimentation
- Recognizing the value of iterative testing
- Learning to work with multiple codebases simultaneously
- Debugging skills when dealing with unfamiliar code
- Documentation as a learning tool
- The value of comparative analysis
- Time management for long-term projects

---

## **11. Conclusion (1 page)**

- Summarize your journey
    - From initial decision to compare AIs
    - Through checkers and chess implementations
    - To tournament infrastructure
- Key insights about AI
    - Code generation quality varies significantly
    - Different AIs have different strengths
    - Interface standardization is crucial
- Key insights about self-directed learning
    - Importance of documentation
    - Value of comparative analysis
    - Learning through building infrastructure
- How the project prepared you for future courses or careers
    - Working with multiple codebases
    - Building adapter systems
    - Systematic evaluation and testing
- Final reflection on the impact of doing a long-term independent project
    - Skills gained
    - Knowledge acquired
    - Confidence built

## Things to maybe add

1. Found interesting that some imported 'chess' while others did not


## Template
User interface quality and ease of play 

Code documentation and commenting 

Functionality and bug-free execution 

Speed of generating the code 

Code structure and organization 

Success rate 

Performance 

