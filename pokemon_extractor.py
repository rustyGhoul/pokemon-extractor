#!/usr/bin/env python3
"""
Pokemon Data Extractor
Fetches Pokemon data from the PokeAPI and exports to CSV format.

Author: Brett Borjeson
Created: December 2025
"""

import requests
import csv
import json
from typing import List, Dict, Optional
import time


class PokemonExtractor:
    """Extract and process Pokemon data from PokeAPI."""
    
    BASE_URL = "https://pokeapi.co/api/v2"
    
    def __init__(self, limit: int = 20):
        """
        Initialize the extractor.
        
        Args:
            limit: Number of Pokemon to fetch (default: 20)
        """
        self.limit = limit
        self.pokemon_data = []
        
    def fetch_pokemon_list(self) -> List[Dict]:
        """
        Fetch list of Pokemon from PokeAPI.
        
        Returns:
            List of Pokemon dictionaries with basic info
        """
        try:
            print(f"Fetching {self.limit} Pokemon from PokeAPI...")
            url = f"{self.BASE_URL}/pokemon?limit={self.limit}&offset=0"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            return data.get('results', [])
        
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Pokemon list: {e}")
            return []
    
    def fetch_pokemon_details(self, pokemon_url: str) -> Optional[Dict]:
        """
        Fetch detailed information for a single Pokemon.
        
        Args:
            pokemon_url: URL to the Pokemon's detailed data
            
        Returns:
            Dictionary with Pokemon details or None if failed
        """
        try:
            response = requests.get(pokemon_url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract relevant data
            return {
                'name': data.get('name', 'Unknown'),
                'id': data.get('id', 'N/A'),
                'height': data.get('height', 'N/A'),
                'weight': data.get('weight', 'N/A'),
                'base_experience': data.get('base_experience', 'N/A'),
                'types': ', '.join([t['type']['name'] for t in data.get('types', [])]),
                'abilities': ', '.join([a['ability']['name'] for a in data.get('abilities', [])]),
            }
        
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Pokemon details: {e}")
            return None
    
    def extract_all(self) -> List[Dict]:
        """
        Extract all Pokemon data.
        
        Returns:
            List of dictionaries containing Pokemon data
        """
        pokemon_list = self.fetch_pokemon_list()
        
        if not pokemon_list:
            print("No Pokemon found.")
            return []
        
        print(f"Fetching details for {len(pokemon_list)} Pokemon...\n")
        
        for index, pokemon in enumerate(pokemon_list, 1):
            print(f"  [{index}/{len(pokemon_list)}] Processing {pokemon['name']}...", end='\r')
            
            details = self.fetch_pokemon_details(pokemon['url'])
            if details:
                self.pokemon_data.append(details)
            
            # Be nice to the API - small delay between requests
            time.sleep(0.1)
        
        print(f"\n✓ Successfully fetched {len(self.pokemon_data)} Pokemon!\n")
        return self.pokemon_data
    
    def export_to_csv(self, filename: str = 'pokemon_data.csv') -> bool:
        """
        Export Pokemon data to CSV file.
        
        Args:
            filename: Output CSV filename
            
        Returns:
            True if successful, False otherwise
        """
        if not self.pokemon_data:
            print("No data to export. Run extract_all() first.")
            return False
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['name', 'id', 'height', 'weight', 'base_experience', 'types', 'abilities']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                writer.writerows(self.pokemon_data)
            
            print(f"✓ Data exported to '{filename}'")
            print(f"  Total records: {len(self.pokemon_data)}")
            return True
        
        except IOError as e:
            print(f"Error writing to file: {e}")
            return False
    
    def export_to_json(self, filename: str = 'pokemon_data.json') -> bool:
        """
        Export Pokemon data to JSON file.
        
        Args:
            filename: Output JSON filename
            
        Returns:
            True if successful, False otherwise
        """
        if not self.pokemon_data:
            print("No data to export. Run extract_all() first.")
            return False
        
        try:
            with open(filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(self.pokemon_data, jsonfile, indent=2, ensure_ascii=False)
            
            print(f"✓ Data exported to '{filename}'")
            print(f"  Total records: {len(self.pokemon_data)}")
            return True
        
        except IOError as e:
            print(f"Error writing to file: {e}")
            return False


def main():
    """Main execution function."""
    print("=" * 60)
    print("Pokemon Data Extractor")
    print("=" * 60 + "\n")
    
    # Create extractor and fetch data for first 50 Pokemon
    extractor = PokemonExtractor(limit=50)
    extractor.extract_all()
    
    # Export to both CSV and JSON
    extractor.export_to_csv('pokemon_data.csv')
    extractor.export_to_json('pokemon_data.json')
    
    print("\n" + "=" * 60)
    print("Done! Check pokemon_data.csv and pokemon_data.json")
    print("=" * 60)


if __name__ == '__main__':
    main()