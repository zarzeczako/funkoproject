"""
Synthetic Funko Pop Sales Dataset Generator
============================================
Generates a realistic synthetic dataset of 5,000 Funko Pop sales with hidden patterns
suitable for ML pipeline testing (PCA, K-Means clustering, etc.).

Hidden Patterns Embedded:
- Condition significantly impacts price (40-60% discount for damage/OOB)
- Anime exclusive figures command premium prices with higher volatility
- Older release years correlate with higher prices (collectibility)
- Realistic noise ensures non-formulaic appearance

Author: Data Scientist
Date: 2026
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Tuple, List, Dict
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FunkoDataGenerator:
    """Generate synthetic Funko Pop sales data with realistic patterns."""
    
    def __init__(self, random_seed: int = 42, n_records: int = 5000):
        np.random.seed(random_seed)
        self.n_records = n_records
        self.data = {}
        
        # Rozszerzone franczyzy o aktualne trendy
        self.franchises = {
            'Marvel': {'base_multiplier': 1.2, 'exclusivity_boost': 0.3},
            'Star Wars': {'base_multiplier': 1.15, 'exclusivity_boost': 0.25},
            'Anime': {'base_multiplier': 1.5, 'exclusivity_boost': 0.6},
            'Invincible': {'base_multiplier': 1.45, 'exclusivity_boost': 0.5}, # High Hype
            'Fallout': {'base_multiplier': 1.35, 'exclusivity_boost': 0.4},    # High Hype
            'Demon Slayer': {'base_multiplier': 1.4, 'exclusivity_boost': 0.55},
            'Disney': {'base_multiplier': 1.0, 'exclusivity_boost': 0.2},
            'DC': {'base_multiplier': 1.1, 'exclusivity_boost': 0.22},
            'Gaming': {'base_multiplier': 0.95, 'exclusivity_boost': 0.15},
            'Movies': {'base_multiplier': 1.05, 'exclusivity_boost': 0.18},
            'Sports': {'base_multiplier': 0.85, 'exclusivity_boost': 0.1},
        }
        
        # Dodanie konkretnych postaci, o które prosiłeś + dodatkowy hype
        self.popular_franchises = {
            'Marvel': ['Spider-Man', 'Iron Man', 'Wolverine (X-Men 97)', 'Magneto'],
            'Star Wars': ['Yoda', 'Darth Vader', 'Mandalorian', 'Ahsoka Tano'],
            'Anime': ['Luffy', 'Naruto', 'Zoro', 'Sukuna', 'Goku'],
            'Invincible': ['Omni-Man', 'Battle Beast', 'Invincible (Mark)', 'Atom Eve'],
            'Fallout': ['Vault Boy', 'The Ghoul', 'Lucy MacLean', 'Power Armor T-60'],
            'Demon Slayer': ['Tanjiro', 'Nezuko', 'Rengoku', 'Zenitsu'],
            'Disney': ['Mickey Mouse', 'Stitch', 'Elsa'],
            'DC': ['Batman', 'Joker', 'Superman'],
            'Gaming': ['Pikachu', 'Mario', 'Sonic', 'Kratos'],
            'Movies': ['John Wick', 'Ghostface', 'Pennywise'],
            'Sports': ['LeBron James', 'Michael Jordan', 'Messi'],
        }
        
        self.conditions = ['Mint', 'Minor Damage', 'Out of Box']
        self.condition_price_multipliers = {
            'Mint': 1.0,
            'Minor Damage': 0.55,  # 45% discount
            'Out of Box': 0.40     # 60% discount
        }
        
        logger.info(f"FunkoDataGenerator initialized with seed={random_seed}, n_records={n_records}")
    
    def generate_transaction_ids(self) -> np.ndarray:
        """
        Generate unique transaction IDs.
        
        Returns:
            np.ndarray: Array of transaction IDs in format TXN_0001, TXN_0002, etc.
        """
        return np.array([f"TXN_{i+1:05d}" for i in range(self.n_records)])
    
    def generate_franchises(self) -> np.ndarray:
        # Suma wag musi wynosić 1.0. Rozdzielamy to na 11 kategorii.
        weights = np.array([
            0.15, # Marvel
            0.12, # Star Wars
            0.13, # Anime
            0.10, # Invincible
            0.10, # Fallout
            0.10, # Demon Slayer
            0.10, # Disney
            0.08, # DC
            0.05, # Gaming
            0.05, # Movies
            0.02  # Sports
        ])
        franchises = np.random.choice(
            list(self.franchises.keys()),
            size=self.n_records,
            p=weights
        )
        return franchises
    
    def generate_item_names(self, franchises: np.ndarray) -> np.ndarray:
        """
        Generate item names based on franchise.
        
        Args:
            franchises: Array of franchise names
        
        Returns:
            np.ndarray: Array of item names
        """
        item_names = []
        
        for franchise in franchises:
            characters = self.popular_franchises.get(franchise, ['Generic Figure'])
            character = np.random.choice(characters)
            
            # Add variant information for realism
            variant_options = ['Classic', 'Glow-in-the-Dark', 'Chase', 'Convention', 'Diamond', 'Gold', '']
            variant = np.random.choice(variant_options, p=[0.40, 0.20, 0.15, 0.10, 0.05, 0.05, 0.05])
            
            if variant:
                item_name = f"Funko Pop {franchise} - {character} ({variant})"
            else:
                item_name = f"Funko Pop {franchise} - {character}"
            
            item_names.append(item_name)
        
        return np.array(item_names)
    
    def generate_release_years(self) -> np.ndarray:
        """
        Generate release years with realistic distribution.
        
        Most Funko Pops released in recent years, but older ones are more collectible.
        
        Returns:
            np.ndarray: Array of release years (2010-2026)
        """
        # Distribution: skewed towards more recent, but with older collectibles
        years = np.random.normal(loc=2020, scale=4, size=self.n_records)
        years = np.clip(years, 2010, 2026).astype(int)
        return years
    
    def generate_conditions(self) -> np.ndarray:
        """
        Generate condition states with realistic distribution.
        
        Returns:
            np.ndarray: Array of condition states
        """
        # Most are either Mint or Out of Box, fewer have minor damage
        conditions = np.random.choice(
            self.conditions,
            size=self.n_records,
            p=[0.50, 0.15, 0.35]  # Mint, Minor Damage, Out of Box
        )
        return conditions
    
    def generate_exclusivity_flags(self, franchises: np.ndarray) -> np.ndarray:
        exclusivity = np.zeros(self.n_records, dtype=bool)
        
        for i, franchise in enumerate(franchises):
            # Serie premium mają wyższy współczynnik unikalności rynkowej
            if franchise in ['Invincible', 'Anime', 'Demon Slayer']:
                prob = 0.28
            elif franchise in ['Fallout', 'Marvel', 'Star Wars']:
                prob = 0.18
            else:
                prob = 0.08
            
            exclusivity[i] = np.random.random() < prob
        
        return exclusivity
    
    def generate_sale_dates(self) -> np.ndarray:
        """
        Generate sale dates in the last 6 months.
        
        Returns:
            np.ndarray: Array of datetime objects
        """
        today = datetime.now()
        six_months_ago = today - timedelta(days=180)
        
        # Random number of days between now and 6 months ago
        days_offset = np.random.randint(0, 180, size=self.n_records)
        sale_dates = np.array([
            (six_months_ago + timedelta(days=int(offset))).strftime('%Y-%m-%d')
            for offset in days_offset
        ])
        
        return sale_dates
    
    def calculate_base_price(
        self,
        release_year: int,
        franchise: str,
        is_exclusive: bool
    ) -> float:
        """
        Calculate base price with hidden patterns.
        
        Patterns:
        - Older figures (pre-2018) have higher base prices (collectibility premium)
        - Anime franchise has premium pricing
        - Exclusive figures have significant markup
        - Different franchises have different base values
        
        Args:
            release_year: Year the figure was released
            franchise: Franchise name
            is_exclusive: Whether figure is exclusive variant
        
        Returns:
            float: Base price before noise and condition adjustments
        """
        # Start with franchise base price ($10-15 for most, $20 for premium)
        base_price = np.random.uniform(10, 15)
        
        # Franchise multiplier
        franchise_config = self.franchises.get(franchise, {'base_multiplier': 1.0, 'exclusivity_boost': 0.1})
        base_price *= franchise_config['base_multiplier']
        
        # Age premium (older = more valuable for collectors)
        # Linear relationship: 2010 figures worth ~2x, 2026 figures worth ~1x
        age_factor = 1 + (2026 - release_year) * 0.05  # 5% increase per year
        base_price *= age_factor
        
        # Exclusivity boost
        if is_exclusive:
            exclusivity_boost = franchise_config['exclusivity_boost']
            base_price *= (1 + exclusivity_boost)
        
        return base_price
    
    def generate_prices(
        self,
        release_years: np.ndarray,
        franchises: np.ndarray,
        exclusivity_flags: np.ndarray,
        conditions: np.ndarray
    ) -> np.ndarray:
        """
        Generate sale prices with embedded patterns and realistic noise.
        
        Args:
            release_years: Array of release years
            franchises: Array of franchises
            exclusivity_flags: Array of exclusivity booleans
            conditions: Array of conditions
        
        Returns:
            np.ndarray: Array of sale prices
        """
        prices = np.zeros(self.n_records)
        
        for i in range(self.n_records):
            # Calculate base price
            base_price = self.calculate_base_price(
                release_years[i],
                franchises[i],
                exclusivity_flags[i]
            )
            
            # Apply condition discount
            condition_multiplier = self.condition_price_multipliers.get(conditions[i], 1.0)
            conditioned_price = base_price * condition_multiplier
            
            # Add realistic noise
            # Premium/exclusive items have higher volatility
            franchise_config = self.franchises.get(franchises[i], {'base_multiplier': 1.0})
            volatility = 0.15  # 15% standard deviation
            
            if franchises[i] == 'Anime' and exclusivity_flags[i]:
                volatility = 0.25  # Higher volatility for anime exclusives
            elif exclusivity_flags[i]:
                volatility = 0.20  # Moderate volatility for other exclusives
            
            noise = np.random.normal(loc=1.0, scale=volatility)
            final_price = conditioned_price * noise
            
            # Ensure price is reasonable (between $5 and $500)
            final_price = np.clip(final_price, 5.0, 500.0)
            
            prices[i] = final_price
        
        return prices
    
    def generate_dataset(self) -> pd.DataFrame:
        """
        Generate the complete synthetic dataset.
        
        Returns:
            pd.DataFrame: Synthetic Funko Pop sales data
        """
        logger.info("Generating synthetic Funko Pop sales dataset...")
        
        # Generate each column
        logger.info("  - Generating transaction IDs...")
        transaction_ids = self.generate_transaction_ids()
        
        logger.info("  - Generating franchises...")
        franchises = self.generate_franchises()
        
        logger.info("  - Generating item names...")
        item_names = self.generate_item_names(franchises)
        
        logger.info("  - Generating release years...")
        release_years = self.generate_release_years()
        
        logger.info("  - Generating conditions...")
        conditions = self.generate_conditions()
        
        logger.info("  - Generating exclusivity flags...")
        exclusivity_flags = self.generate_exclusivity_flags(franchises)
        
        logger.info("  - Generating sale dates...")
        sale_dates = self.generate_sale_dates()
        
        logger.info("  - Calculating sale prices...")
        prices = self.generate_prices(release_years, franchises, exclusivity_flags, conditions)
        
        # Assemble DataFrame
        df = pd.DataFrame({
            'transaction_id': transaction_ids,
            'item_name': item_names,
            'franchise': franchises,
            'release_year': release_years,
            'condition': conditions,
            'is_exclusive': exclusivity_flags,
            'sale_date': sale_dates,
            'sale_price': np.round(prices, 2)
        })
        
        logger.info(f"Successfully generated {len(df)} records")
        return df
    
    @staticmethod
    def validate_and_summarize(df: pd.DataFrame) -> None:
        """
        Validate data quality and print summary statistics.
        
        Args:
            df: DataFrame to validate
        """
        logger.info("\n" + "="*80)
        logger.info("DATASET VALIDATION & SUMMARY STATISTICS")
        logger.info("="*80)
        
        # Basic info
        logger.info(f"\nDataset Shape: {df.shape[0]} rows, {df.shape[1]} columns")
        logger.info(f"Data Types:\n{df.dtypes}")
        
        # Missing values
        logger.info(f"\nMissing Values:\n{df.isnull().sum()}")
        
        # Price statistics
        logger.info(f"\nPrice Statistics:")
        logger.info(f"  Mean: ${df['sale_price'].mean():.2f}")
        logger.info(f"  Median: ${df['sale_price'].median():.2f}")
        logger.info(f"  Std Dev: ${df['sale_price'].std():.2f}")
        logger.info(f"  Min: ${df['sale_price'].min():.2f}")
        logger.info(f"  Max: ${df['sale_price'].max():.2f}")
        
        # Franchise distribution
        logger.info(f"\nFranchise Distribution:")
        franchise_counts = df['franchise'].value_counts()
        for franchise, count in franchise_counts.items():
            pct = (count / len(df)) * 100
            logger.info(f"  {franchise}: {count} ({pct:.1f}%)")
        
        # Condition distribution
        logger.info(f"\nCondition Distribution:")
        condition_counts = df['condition'].value_counts()
        for condition, count in condition_counts.items():
            pct = (count / len(df)) * 100
            logger.info(f"  {condition}: {count} ({pct:.1f}%)")
        
        # Exclusivity distribution
        exclusive_count = df['is_exclusive'].sum()
        exclusive_pct = (exclusive_count / len(df)) * 100
        logger.info(f"\nExclusivity: {exclusive_count} exclusive ({exclusive_pct:.1f}%)")
        
        # Price by condition
        logger.info(f"\nAverage Price by Condition:")
        for condition in df['condition'].unique():
            avg_price = df[df['condition'] == condition]['sale_price'].mean()
            logger.info(f"  {condition}: ${avg_price:.2f}")
        
        # Price by franchise
        logger.info(f"\nAverage Price by Franchise:")
        for franchise in sorted(df['franchise'].unique()):
            avg_price = df[df['franchise'] == franchise]['sale_price'].mean()
            logger.info(f"  {franchise}: ${avg_price:.2f}")
        
        # Price by exclusivity
        logger.info(f"\nAverage Price by Exclusivity:")
        non_exclusive_avg = df[~df['is_exclusive']]['sale_price'].mean()
        exclusive_avg = df[df['is_exclusive']]['sale_price'].mean()
        logger.info(f"  Non-Exclusive: ${non_exclusive_avg:.2f}")
        logger.info(f"  Exclusive: ${exclusive_avg:.2f}")
        logger.info(f"  Exclusive Premium: {((exclusive_avg/non_exclusive_avg - 1) * 100):.1f}%")
        
        # Age analysis
        logger.info(f"\nPrice by Release Year:")
        for year in sorted(df['release_year'].unique())[-5:]:  # Last 5 years
            avg_price = df[df['release_year'] == year]['sale_price'].mean()
            count = len(df[df['release_year'] == year])
            logger.info(f"  {year}: ${avg_price:.2f} (n={count})")
        
        # Anime + Exclusive analysis (premium pattern)
        logger.info(f"\nAnime Exclusive Analysis (Premium Pattern):")
        anime_exclusive = df[(df['franchise'] == 'Anime') & (df['is_exclusive'])]
        if len(anime_exclusive) > 0:
            avg_price = anime_exclusive['sale_price'].mean()
            logger.info(f"  Anime Exclusive: ${avg_price:.2f} (n={len(anime_exclusive)})")
        
        anime_regular = df[(df['franchise'] == 'Anime') & (~df['is_exclusive'])]
        if len(anime_regular) > 0:
            avg_price = anime_regular['sale_price'].mean()
            logger.info(f"  Anime Regular: ${avg_price:.2f} (n={len(anime_regular)})")
        
        logger.info("="*80 + "\n")


def main() -> None:
    """Main execution function."""
    
    # Generate dataset
    generator = FunkoDataGenerator(random_seed=42, n_records=5000)
    df = generator.generate_dataset()
    
    # Validate and summarize
    FunkoDataGenerator.validate_and_summarize(df)
    
    # Save to CSV
    output_file = 'synthetic_funko_sales.csv'
    df.to_csv(output_file, index=False)
    logger.info(f"✅ Dataset saved to: {output_file}")
    
    # Display first few records
    logger.info("\nFirst 10 records:")
    logger.info(df.head(10).to_string())
    
    # ML Pattern Verification
    logger.info("\n" + "="*80)
    logger.info("ML PATTERN VERIFICATION (Hidden Patterns for Discovery)")
    logger.info("="*80)
    
    logger.info("\n1. CONDITION IMPACT (Expected: 40-60% discount for damage/OOB)")
    mint_price = df[df['condition'] == 'Mint']['sale_price'].mean()
    minor_damage_price = df[df['condition'] == 'Minor Damage']['sale_price'].mean()
    oob_price = df[df['condition'] == 'Out of Box']['sale_price'].mean()
    
    logger.info(f"   Mint Average: ${mint_price:.2f}")
    logger.info(f"   Minor Damage Average: ${minor_damage_price:.2f} ({((minor_damage_price/mint_price - 1) * 100):.1f}%)")
    logger.info(f"   Out of Box Average: ${oob_price:.2f} ({((oob_price/mint_price - 1) * 100):.1f}%)")
    
    logger.info("\n2. ANIME EXCLUSIVE PREMIUM (Expected: High volatility, high base price)")
    anime_exclusive_avg = df[(df['franchise'] == 'Anime') & (df['is_exclusive'])]['sale_price'].mean()
    anime_regular_avg = df[(df['franchise'] == 'Anime') & (~df['is_exclusive'])]['sale_price'].mean()
    anime_exclusive_std = df[(df['franchise'] == 'Anime') & (df['is_exclusive'])]['sale_price'].std()
    
    logger.info(f"   Anime Exclusive: ${anime_exclusive_avg:.2f} (σ=${anime_exclusive_std:.2f})")
    logger.info(f"   Anime Regular: ${anime_regular_avg:.2f}")
    if anime_exclusive_avg > 0:
        logger.info(f"   Premium: {((anime_exclusive_avg/anime_regular_avg - 1) * 100):.1f}%")
    
    logger.info("\n3. AGE COLLECTIBILITY (Expected: Older figures = higher prices)")
    old_figures = df[df['release_year'] < 2018]['sale_price'].mean()
    recent_figures = df[df['release_year'] >= 2023]['sale_price'].mean()
    logger.info(f"   Pre-2018 Figures: ${old_figures:.2f}")
    logger.info(f"   2023+ Figures: ${recent_figures:.2f}")
    logger.info(f"   Collectibility Premium: {((old_figures/recent_figures - 1) * 100):.1f}%")
    
    logger.info("\n4. NOISE REALISM (Price distribution should show realistic variance)")
    logger.info(f"   Price Coefficient of Variation: {(df['sale_price'].std() / df['sale_price'].mean()):.2f}")
    logger.info(f"   Skewness: {df['sale_price'].skew():.2f} (Should be > 0 - right-skewed)")
    
    logger.info("="*80 + "\n")


if __name__ == "__main__":
    main()
