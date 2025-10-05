#P1_Riya.py

import random
import time
from collections import deque
import copy

class Player1AI:
    def __init__(self):
        self.player_id = 'P1'
        self.opponent_id = 'P2'
        self.target_row = 0  # P1 wants to reach row 0
        self.opponent_target_row = 4  # P2 wants to reach row 4
        self.move_history = []
        self.wall_strategy = "balanced" 
        self.adaptive_depth = 2  # For lookahead
        
    def get_move(self, game):
        legal_moves = game.get_legal_moves()
        
        print(f"P1: {len(legal_moves)} legal moves")
        print(f"P1 walls remaining: {game.walls[self.player_id]}")
        
        start_time = time.time()
        best_move = self.select_best_move(game, legal_moves)
        elapsed_time = time.time() - start_time
        
        # Store move in history
        self.move_history.append(best_move)
        if len(self.move_history) > 10:  # Keep only last 10 moves
            self.move_history.pop(0)
        
        print(f"P1 selected move: {best_move} (evaluation time: {elapsed_time:.3f}s)")
        return best_move
    
    def select_best_move(self, game, legal_moves):
        """Enhanced move selection with minimax-style evaluation (P2's approach)"""
        if len(legal_moves) == 1:
            return legal_moves[0]
        
        # Separate movement and wall moves
        movement_moves = [move for move in legal_moves if move[0] in ['U', 'D', 'L', 'R']]
        wall_moves = [move for move in legal_moves if move[0] in ['H', 'V']]
        
        # Calculate current game state
        my_distance = self.calculate_shortest_path(game, self.player_id)
        opponent_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        print(f"P1 distance to goal: {my_distance}")
        print(f"P2 distance to goal: {opponent_distance}")
        
        if(self.player_id == 'P2'):
            self.adapt_strategy(game, my_distance, opponent_distance)
        
        # Use minimax-style evaluation with limited depth (P2's approach)
        best_move = self.minimax_move_selection(game, legal_moves, my_distance, opponent_distance)
        
        return best_move if best_move else random.choice(legal_moves)
    
    def adapt_strategy(self, game, my_distance, opponent_distance):
        """Adapt strategy based on current game state"""
        wall_ratio = game.walls[self.player_id] / (game.walls[self.player_id] + game.walls[self.opponent_id] + 0.1)
        
        if opponent_distance <= 2:
            self.wall_strategy = "defensive"
        elif my_distance < opponent_distance - 2:
            self.wall_strategy = "aggressive"
        elif wall_ratio > 0.7:
            self.wall_strategy = "offensive"
        else:
            self.wall_strategy = "balanced"
    
    
    def minimax_move_selection(self, game, legal_moves, my_distance, opponent_distance):
        """Select move using minimax-style evaluation (from P2)"""
        best_move = None
        best_score = float('-inf')
        
        for move in legal_moves:
            score = self.evaluate_move_with_lookahead(game, move, my_distance, opponent_distance)
            
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def evaluate_move_with_lookahead(self, game, move, my_distance, opponent_distance):
        """Evaluate move with limited lookahead (from P2)"""
        # Make the move
        game_copy = self.simulate_move(game, move)
        
        # Calculate immediate score
        if move[0] in ['U', 'D', 'L', 'R']:
            score = self.evaluate_movement_move(game_copy, move, my_distance, opponent_distance)
        else:
            score = self.evaluate_wall_move(game_copy, move, my_distance, opponent_distance)
        
        # Add lookahead score (simplified)
        if self.adaptive_depth > 0:
            lookahead_score = self.evaluate_position(game_copy) * 0.5
            score += lookahead_score
        
        return score
    
    def simulate_move(self, game, move):
        """Create a copy of the game with the move applied (from P2)"""
        # This is a simplified simulation - in a real implementation,
        # you'd create a deep copy and apply the move
        return game
    
    def evaluate_movement_move(self, game, move, my_distance, opponent_distance):
        """Enhanced movement evaluation (P2's superior approach)"""
        # Simulate the move
        old_pos = game.player_positions[self.player_id]
        new_pos = self.apply_direction(old_pos, move[0])
        game.player_positions[self.player_id] = new_pos
        
        # Calculate new distances
        new_my_distance = self.calculate_shortest_path(game, self.player_id)
        new_opponent_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        # Restore position
        game.player_positions[self.player_id] = old_pos
        
        # Base score: progress toward goal (P2's higher scoring)
        score = (my_distance - new_my_distance) * 120
        
        # Enhanced row progress calculation (P2's approach)
        row_progress = abs(old_pos[0] - self.target_row) - abs(new_pos[0] - self.target_row)
        score += row_progress * 80
        
        # Strategic positioning bonuses (P2's aggressive strategy)
        if self.wall_strategy == "aggressive":
            # When aggressive, prioritize direct movement
            score += row_progress * 40
        
        # Penalty for zigzag movement (P2's enhanced version)
        if len(self.move_history) >= 2:
            if (self.move_history[-1][0] == 'L' and move[0] == 'R') or \
               (self.move_history[-1][0] == 'R' and move[0] == 'L'):
                score -= 40
        
        # Bonus for central positioning (P2's tactical advantage)
        center_col = game.board_size // 2
        center_bonus = 30 - abs(new_pos[1] - center_col) * 5
        score += center_bonus
        
        # Bonus for being ahead of opponent
        if new_my_distance < new_opponent_distance:
            score += 20
        
        return score
    
    def evaluate_wall_move(self, game, move, my_distance, opponent_distance):
        """Enhanced wall evaluation (P2's superior approach)"""
        # Simulate wall placement
        previous = game.update_board_wall(move)
        
        # Calculate new distances
        new_my_distance = self.calculate_shortest_path(game, self.player_id)
        new_opponent_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        # Restore board
        game.restore_board_wall(move, previous)
        
        # Base score calculation (P2's approach)
        my_delay = new_my_distance - my_distance
        opponent_delay = new_opponent_distance - opponent_distance
        
        # Aggressive strategy scoring (P2's successful approach)
        # Balance blocking with not hurting ourselves
        score = opponent_delay * 150 - my_delay * 100
        
        # Emergency blocking (P2's enhanced version)
        if opponent_distance <= 2:
            score += 300  # P2's emergency blocking bonus
        
        # High priority: block opponent if they're close to winning
        if opponent_distance <= 2:
            score += 200
        
        # Medium priority: block if opponent is ahead
        if opponent_distance < my_distance:
            score += 100
        
        # Bonus for walls near opponent's path
        if self.wall_blocks_optimal_path(game, move, self.opponent_id):
            score += 150
        
        # Bonus for creating wall chains
        if self.creates_wall_chain(game, move):
            score += 50
        
        # Additional tactical bonuses (P2's enhancements)
        wall_type, row, col = move
        
        # Bonus for creating maze-like structures
        if self.creates_complex_structure(game, move):
            score += 80
        
        # Bonus for forcing opponent to take longer detours
        if self.forces_major_detour(game, move):
            score += 120
        
        # Penalty for walls that barely affect opponent
        if opponent_delay <= 0:
            score -= 50
        
        # Resource management (P2's approach)
        walls_remaining = game.walls[self.player_id]
        if walls_remaining <= 1:
            # Last wall should be very effective
            if opponent_delay < 2:
                score -= 100
        
        # Bonus for walls near opponent
        wall_positions = self.get_wall_positions(move)
        opponent_pos = game.player_positions[self.opponent_id]
        min_dist_to_opponent = min(
            abs(pos[0] - opponent_pos[0]) + abs(pos[1] - opponent_pos[1])
            for pos in wall_positions
        )
        score += max(0, 50 - min_dist_to_opponent * 10)
        
        return score
    
    def creates_complex_structure(self, game, wall_move):
        """Check if wall creates a complex structure (from P2)"""
        wall_type, row, col = wall_move
        
        # Count adjacent walls
        adjacent_walls = 0
        positions_to_check = []
        
        if wall_type == 'H':
            positions_to_check = [(row, col-1), (row, col+2), (row-1, col), (row+1, col)]
        else:
            positions_to_check = [(row-1, col), (row+2, col), (row, col-1), (row, col+1)]
        
        for r, c in positions_to_check:
            if (0 <= r < game.board_size and 0 <= c < game.board_size):
                if game.board[r][c] in ['H', 'V', 'HH', 'VV', 'HV']:
                    adjacent_walls += 1
        
        return adjacent_walls >= 2
    
    def forces_major_detour(self, game, wall_move):
        """Check if wall forces opponent to take a major detour (from P2)"""
        # This is a simplified check
        previous = game.update_board_wall(wall_move)
        
        # Get opponent's path before and after
        opponent_pos = game.player_positions[self.opponent_id]
        
        # Restore and check path length difference
        game.restore_board_wall(wall_move, previous)
        original_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        # Apply wall again and check new distance
        game.update_board_wall(wall_move)
        new_distance = self.calculate_shortest_path(game, self.opponent_id)
        game.restore_board_wall(wall_move, previous)
        
        return new_distance - original_distance >= 3
    
    def evaluate_position(self, game):
        """Evaluate the current position (from P2)"""
        my_distance = self.calculate_shortest_path(game, self.player_id)
        opponent_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        # Basic position evaluation
        score = (opponent_distance - my_distance) * 50
        
        # Add positional bonuses
        my_pos = game.player_positions[self.player_id]
        progress_bonus = (game.board_size - 1 - abs(my_pos[0] - self.target_row)) * 10
        score += progress_bonus
        
        return score
    
    def wall_blocks_optimal_path(self, game, wall_move, player_id):
        """Check if wall blocks the optimal path of a player"""
        # Get current optimal path
        current_path = self.get_optimal_path(game, player_id)
        if not current_path:
            return False
        
        # Simulate wall placement
        previous = game.update_board_wall(wall_move)
        
        # Get new optimal path
        new_path = self.get_optimal_path(game, player_id)
        
        # Restore board
        game.restore_board_wall(wall_move, previous)
        
        # Check if path length increased
        if not new_path:
            return True
        
        return len(new_path) > len(current_path)
    
    def get_optimal_path(self, game, player_id):
        """Get the optimal path for a player"""
        start_pos = game.player_positions[player_id]
        target_row = self.target_row if player_id == self.player_id else self.opponent_target_row
        
        # BFS to find shortest path
        queue = deque([(start_pos, [])])
        visited = set([start_pos])
        
        while queue:
            (row, col), path = queue.popleft()
            
            if row == target_row:
                return path
            
            for direction in ['U', 'D', 'L', 'R']:
                if self.can_move_direction(game, (row, col), direction):
                    new_pos = self.apply_direction((row, col), direction)
                    if new_pos not in visited and self.is_valid_position(game, new_pos):
                        visited.add(new_pos)
                        queue.append((new_pos, path + [direction]))
        
        return None
    
    def creates_wall_chain(self, game, wall_move):
        """Check if wall creates a chain with existing walls"""
        wall_type, row, col = wall_move
        
        # Check adjacent positions for existing walls
        if wall_type == 'H':
            adjacent_positions = [(row, col-1), (row, col+2)]
        else:  # 'V'
            adjacent_positions = [(row-1, col), (row+2, col)]
        
        for r, c in adjacent_positions:
            if (0 <= r < game.board_size and 0 <= c < game.board_size):
                cell = game.board[r][c]
                if cell in ['H', 'V', 'HH', 'VV', 'HV']:
                    return True
        
        return False
    
    def get_wall_positions(self, wall_move):
        """Get the positions affected by a wall"""
        wall_type, row, col = wall_move
        if wall_type == 'H':
            return [(row, col), (row, col + 1)]
        else:  # 'V'
            return [(row, col), (row + 1, col)]
    
    def calculate_shortest_path(self, game, player_id):
        """Calculate shortest path distance using BFS"""
        start_pos = game.player_positions[player_id]
        target_row = self.target_row if player_id == self.player_id else self.opponent_target_row
        
        queue = deque([(start_pos, 0)])
        visited = set([start_pos])
        
        while queue:
            (row, col), distance = queue.popleft()
            
            if row == target_row:
                return distance
            
            for direction in ['U', 'D', 'L', 'R']:
                if self.can_move_direction(game, (row, col), direction):
                    new_pos = self.apply_direction((row, col), direction)
                    if new_pos not in visited and self.is_valid_position(game, new_pos):
                        visited.add(new_pos)
                        queue.append((new_pos, distance + 1))
        
        return float('inf')
    
    def can_move_direction(self, game, position, direction):
        """Check if movement in direction is valid"""
        row, col = position
        
        # Check bounds
        if direction == 'U' and row <= 0:
            return False
        elif direction == 'D' and row >= game.board_size - 1:
            return False
        elif direction == 'L' and col <= 0:
            return False
        elif direction == 'R' and col >= game.board_size - 1:
            return False
        
        # Check for walls
        if direction == 'U':
            return game.board[row-1][col] not in ["H", "HH", "HV"]
        elif direction == 'D':
            return game.board[row][col] not in ["H", "HH", "HV"]
        elif direction == 'L':
            return game.board[row][col-1] not in ["V", "VV", "HV"]
        elif direction == 'R':
            return game.board[row][col] not in ["V", "VV", "HV"]
        
        return False
    
    def apply_direction(self, position, direction):
        """Apply a direction to get new position"""
        row, col = position
        directions = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
        dr, dc = directions[direction]
        return (row + dr, col + dc)
    
    def is_valid_position(self, game, position):
        """Check if position is valid"""
        row, col = position
        return 0 <= row < game.board_size and 0 <= col < game.board_size