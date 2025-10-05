# P2_Riya.py

import random
import time
from collections import deque
import copy

class Player2AI:
    def __init__(self):
        self.player_id = 'P2'
        self.opponent_id = 'P1'
        self.target_row = 4  # P2 wants to reach row 4
        self.opponent_target_row = 0  # P1 wants to reach row 0
        self.move_history = []
        self.wall_strategy = "aggressive"  # Default strategy
        self.adaptive_depth = 2  # For lookahead
        
    def get_move(self, game):
        legal_moves = game.get_legal_moves()
        
        print(f"P2: {len(legal_moves)} legal moves")
        print(f"P2 walls remaining: {game.walls[self.player_id]}")
        
        start_time = time.time()
        best_move = self.select_best_move(game, legal_moves)
        elapsed_time = time.time() - start_time
        
        # Store move in history
        self.move_history.append(best_move)
        if len(self.move_history) > 10:
            self.move_history.pop(0)
        
        print(f"P2 selected move: {best_move} (evaluation time: {elapsed_time:.3f}s)")
        return best_move
    
    def select_best_move(self, game, legal_moves):
        """Enhanced move selection with adaptive strategy"""
        if len(legal_moves) == 1:
            return legal_moves[0]
        
        # Separate movement and wall moves
        movement_moves = [move for move in legal_moves if move[0] in ['U', 'D', 'L', 'R']]
        wall_moves = [move for move in legal_moves if move[0] in ['H', 'V']]
        
        # Calculate current game state
        my_distance = self.calculate_shortest_path(game, self.player_id)
        opponent_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        print(f"P2 distance to goal: {my_distance}")
        print(f"P1 distance to goal: {opponent_distance}")
        
        # Adaptive strategy based on game state
        if(self.player_id == 'P2'):
            self.adapt_strategy(game, my_distance, opponent_distance)
        
        # Use minimax-style evaluation with limited depth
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
        """Select move using minimax-style evaluation"""
        best_move = None
        best_score = float('-inf')
        
        for move in legal_moves:
            score = self.evaluate_move_with_lookahead(game, move, my_distance, opponent_distance)
            
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def evaluate_move_with_lookahead(self, game, move, my_distance, opponent_distance):
        """Evaluate move with limited lookahead"""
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
        """Create a copy of the game with the move applied"""
        # This is a simplified simulation - in a real implementation,
        # you'd create a deep copy and apply the move
        return game
    
    def evaluate_movement_move(self, game, move, my_distance, opponent_distance):
        """Evaluate a movement move with P2's strategy"""
        # Simulate the move
        old_pos = game.player_positions[self.player_id]
        new_pos = self.apply_direction(old_pos, move[0])
        game.player_positions[self.player_id] = new_pos
        
        # Calculate new distances
        new_my_distance = self.calculate_shortest_path(game, self.player_id)
        new_opponent_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        # Restore position
        game.player_positions[self.player_id] = old_pos
        
        # Base score: progress toward goal
        score = (my_distance - new_my_distance) * 120
        
        # Enhanced row progress calculation
        row_progress = abs(old_pos[0] - self.target_row) - abs(new_pos[0] - self.target_row)
        score += row_progress * 80
        
        # Strategic positioning bonuses
        if self.wall_strategy == "aggressive":
            # When aggressive, prioritize direct movement
            score += row_progress * 40
        elif self.wall_strategy == "defensive":
            # When defensive, consider opponent's position
            opponent_pos = game.player_positions[self.opponent_id]
            # Bonus for moves that don't get too close to opponent
            distance_to_opponent = abs(new_pos[0] - opponent_pos[0]) + abs(new_pos[1] - opponent_pos[1])
            if distance_to_opponent > 2:
                score += 20
        
        # Penalty for zigzag movement
        if len(self.move_history) >= 2:
            if (self.move_history[-1][0] == 'L' and move[0] == 'R') or \
               (self.move_history[-1][0] == 'R' and move[0] == 'L'):
                score -= 40
        
        # Bonus for central positioning (tactical advantage)
        center_col = game.board_size // 2
        center_bonus = 30 - abs(new_pos[1] - center_col) * 5
        score += center_bonus
        
        return score
    
    def evaluate_wall_move(self, game, move, my_distance, opponent_distance):
        """Evaluate a wall move with P2's enhanced strategy"""
        # Simulate wall placement
        previous = game.update_board_wall(move)
        
        # Calculate new distances
        new_my_distance = self.calculate_shortest_path(game, self.player_id)
        new_opponent_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        # Restore board
        game.restore_board_wall(move, previous)
        
        # Base score calculation
        my_delay = new_my_distance - my_distance
        opponent_delay = new_opponent_distance - opponent_distance
        
        # Strategy-specific scoring
        if self.wall_strategy == "defensive":
            # Prioritize blocking opponent heavily
            score = opponent_delay * 200 - my_delay * 50
            if opponent_distance <= 2:
                score += 300  # Emergency blocking
        elif self.wall_strategy == "aggressive":
            # Balance blocking with not hurting ourselves
            score = opponent_delay * 150 - my_delay * 100
        elif self.wall_strategy == "offensive":
            # Use walls to create tactical advantages
            score = opponent_delay * 100 - my_delay * 80
            score += self.evaluate_tactical_advantage(game, move) * 50
        else:  # balanced
            score = opponent_delay * 120 - my_delay * 60
        
        # Additional tactical bonuses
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
        
        # Resource management
        walls_remaining = game.walls[self.player_id]
        if walls_remaining <= 1:
            # Last wall should be very effective
            if opponent_delay < 2:
                score -= 100
        
        return score
    
    def evaluate_tactical_advantage(self, game, wall_move):
        """Evaluate tactical advantages of wall placement"""
        wall_type, row, col = wall_move
        score = 0
        
        # Check if wall creates a funnel effect
        if self.creates_funnel(game, wall_move):
            score += 3
        
        # Check if wall splits the board advantageously
        if self.creates_board_split(game, wall_move):
            score += 2
        
        # Check if wall creates multiple path options for us but not opponent
        if self.creates_path_asymmetry(game, wall_move):
            score += 4
        
        return score
    
    def creates_complex_structure(self, game, wall_move):
        """Check if wall creates a complex structure"""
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
        """Check if wall forces opponent to take a major detour"""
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
    
    def creates_funnel(self, game, wall_move):
        """Check if wall creates a funnel effect"""
        # Simplified funnel detection
        wall_type, row, col = wall_move
        
        if wall_type == 'H':
            # Check if this creates a horizontal barrier with limited openings
            return self.count_horizontal_openings(game, row) <= 2
        else:
            # Check if this creates a vertical barrier with limited openings
            return self.count_vertical_openings(game, col) <= 2
    
    def count_horizontal_openings(self, game, row):
        """Count openings in a horizontal line"""
        openings = 0
        for col in range(game.board_size):
            if game.board[row][col] not in ['H', 'HH', 'HV']:
                openings += 1
        return openings
    
    def count_vertical_openings(self, game, col):
        """Count openings in a vertical line"""
        openings = 0
        for row in range(game.board_size):
            if game.board[row][col] not in ['V', 'VV', 'HV']:
                openings += 1
        return openings
    
    def creates_board_split(self, game, wall_move):
        """Check if wall creates a board split"""
        # Simplified board split detection
        return False  # Placeholder - complex to implement properly
    
    def creates_path_asymmetry(self, game, wall_move):
        """Check if wall creates path asymmetry"""
        # Simplified asymmetry detection
        return False  # Placeholder - complex to implement properly
    
    def evaluate_position(self, game):
        """Evaluate the current position"""
        my_distance = self.calculate_shortest_path(game, self.player_id)
        opponent_distance = self.calculate_shortest_path(game, self.opponent_id)
        
        # Basic position evaluation
        score = (opponent_distance - my_distance) * 50
        
        # Add positional bonuses
        my_pos = game.player_positions[self.player_id]
        progress_bonus = (game.board_size - 1 - abs(my_pos[0] - self.target_row)) * 10
        score += progress_bonus
        
        return score
    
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