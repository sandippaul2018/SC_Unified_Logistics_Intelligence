"""
Pricing Engine - Core Dynamic Pricing Logic
=============================================
Author: AI Engineer
Date: January 20, 2026

Purpose:
- Implement the 5-15% revenue optimization logic
- Apply capacity, urgency, and risk-based surcharges
- Generate dynamic pricing with transparent breakdown

Features:
- Lane utilization-based capacity surcharge (10% if capacity > 80%)
- Urgency surcharge for express/priority requests (15%)
- Congestion surcharge for delayed shipments (20%)
- Markdown table output with full pricing breakdown
"""

import pandas as pd
import os
import re
from typing import Optional, Dict, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PricingEngine:
    """
    Dynamic pricing engine for logistics shipments.
    
    Applies intelligent surcharges based on:
    1. Lane capacity utilization (10% if > 80%)
    2. Urgency indicators (15% for express/priority)
    3. Route congestion/risk (20% surcharge)
    """
    
    def __init__(self):
        """Initialize the pricing engine and load necessary data."""
        self.lane_utilization = None
        self.shipments_data = None
        self.rates_data = None
        self._load_data()
    
    def _load_data(self):
        """Load all required data files."""
        try:
            # Load lane utilization data
            lane_path = os.path.join("data", "synthetic", "lane_utilization.csv")
            if os.path.exists(lane_path):
                self.lane_utilization = pd.read_csv(lane_path)
                logger.info(f"Loaded lane utilization data: {len(self.lane_utilization)} lanes")
            else:
                logger.warning(f"Lane utilization file not found: {lane_path}")
                self.lane_utilization = pd.DataFrame()
            
            # Load shipments data
            shipments_path = os.path.join("data", "synthetic", "shipments.csv")
            if os.path.exists(shipments_path):
                self.shipments_data = pd.read_csv(shipments_path)
                logger.info(f"Loaded shipments data: {len(self.shipments_data)} shipments")
            else:
                logger.warning(f"Shipments file not found: {shipments_path}")
                self.shipments_data = pd.DataFrame()
            
            # Load rates data
            rates_path = os.path.join("data", "synthetic", "rates.csv")
            if os.path.exists(rates_path):
                self.rates_data = pd.read_csv(rates_path)
                logger.info(f"Loaded rates data: {len(self.rates_data)} routes")
            else:
                logger.warning(f"Rates file not found: {rates_path}")
                self.rates_data = pd.DataFrame()
        
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
    
    def find_matching_lane(self, origin: str, destination: str, mode: str) -> Optional[Dict]:
        """
        Find matching lane in utilization data.
        
        Args:
            origin: Origin city
            destination: Destination city
            mode: Transport mode (Air, Sea, Road)
        
        Returns:
            Dictionary with lane data or None if not found
        """
        if self.lane_utilization is None or self.lane_utilization.empty:
            return None
        
        # Try exact match first
        match = self.lane_utilization[
            (self.lane_utilization['Origin'].str.contains(origin, case=False, na=False)) &
            (self.lane_utilization['Destination'].str.contains(destination, case=False, na=False)) &
            (self.lane_utilization['Mode'] == mode)
        ]
        
        if not match.empty:
            return match.iloc[0].to_dict()
        
        return None
    
    def calculate_capacity_surcharge(self, origin: str, destination: str, mode: str) -> Tuple[float, str]:
        """
        Calculate capacity-based surcharge (10% if utilization > 80%).
        
        Args:
            origin: Origin city
            destination: Destination city
            mode: Transport mode
        
        Returns:
            Tuple of (surcharge_percent, reason)
        """
        lane = self.find_matching_lane(origin, destination, mode)
        
        if lane is None:
            return 0.0, "No lane utilization data available"
        
        capacity_pct = lane.get('Current_Capacity_Pct', 0)
        
        if capacity_pct > 0.8:
            reason = f"High capacity utilization ({capacity_pct*100:.1f}%) on this lane"
            return 10.0, reason
        
        return 0.0, f"Normal capacity ({capacity_pct*100:.1f}%)"
    
    def calculate_urgency_surcharge(self, query: str) -> Tuple[float, str]:
        """
        Calculate urgency-based surcharge (15% for express/priority).
        
        Args:
            query: Customer query string
        
        Returns:
            Tuple of (surcharge_percent, reason)
        """
        query_lower = query.lower()
        
        urgency_keywords = ['express', 'priority', 'urgent', 'rush', 'asap', 'expedited']
        
        for keyword in urgency_keywords:
            if keyword in query_lower:
                return 15.0, f"Urgent/Priority shipment ('{keyword}' detected)"
        
        return 0.0, "Standard shipping"
    
    def calculate_congestion_surcharge(self, origin: str, destination: str, mode: str) -> Tuple[float, str]:
        """
        Calculate congestion surcharge (20% if delayed shipments exist on route).
        
        Args:
            origin: Origin city
            destination: Destination city
            mode: Transport mode
        
        Returns:
            Tuple of (surcharge_percent, reason)
        """
        if self.shipments_data is None or self.shipments_data.empty:
            return 0.0, "No shipment data available for congestion analysis"
        
        # Find delayed shipments on this route with this mode
        delayed_shipments = self.shipments_data[
            (self.shipments_data['Source'].str.contains(origin, case=False, na=False)) &
            (self.shipments_data['Destination'].str.contains(destination, case=False, na=False)) &
            (self.shipments_data['Transport_Mode'] == mode) &
            (self.shipments_data['Status'] == 'Delayed')
        ]
        
        if not delayed_shipments.empty:
            num_delayed = len(delayed_shipments)
            reason = f"Route congestion: {num_delayed} delayed shipment(s) detected"
            return 20.0, reason
        
        return 0.0, "Route is operating normally"
    
    def calculate_dynamic_price(
        self,
        base_rate: float,
        weight: float,
        origin: str,
        destination: str,
        mode: str,
        query: str,
        carrier: str,
        transit_days: int
    ) -> Dict:
        """
        Calculate the complete dynamic price with all surcharges.
        
        Args:
            base_rate: Base rate per kg from rates.csv
            weight: Shipment weight in kg
            origin: Origin city
            destination: Destination city
            mode: Transport mode
            query: Original customer query
            carrier: Carrier name
            transit_days: Transit time in days
        
        Returns:
            Dictionary with pricing breakdown
        """
        # Calculate base price
        base_price = base_rate * weight
        
        # Calculate surcharges
        capacity_surcharge_pct, capacity_reason = self.calculate_capacity_surcharge(origin, destination, mode)
        urgency_surcharge_pct, urgency_reason = self.calculate_urgency_surcharge(query)
        congestion_surcharge_pct, congestion_reason = self.calculate_congestion_surcharge(origin, destination, mode)
        
        # Calculate surcharge amounts
        capacity_amount = (base_price * capacity_surcharge_pct) / 100
        urgency_amount = (base_price * urgency_surcharge_pct) / 100
        congestion_amount = (base_price * congestion_surcharge_pct) / 100
        
        # Total surcharge
        total_surcharge_pct = capacity_surcharge_pct + urgency_surcharge_pct + congestion_surcharge_pct
        total_surcharge_amount = capacity_amount + urgency_amount + congestion_amount
        
        # Final price
        final_price = base_price + total_surcharge_amount
        
        return {
            'base_rate': base_rate,
            'weight': weight,
            'base_price': base_price,
            'capacity_surcharge_pct': capacity_surcharge_pct,
            'capacity_surcharge_amount': capacity_amount,
            'capacity_reason': capacity_reason,
            'urgency_surcharge_pct': urgency_surcharge_pct,
            'urgency_surcharge_amount': urgency_amount,
            'urgency_reason': urgency_reason,
            'congestion_surcharge_pct': congestion_surcharge_pct,
            'congestion_surcharge_amount': congestion_amount,
            'congestion_reason': congestion_reason,
            'total_surcharge_pct': total_surcharge_pct,
            'total_surcharge_amount': total_surcharge_amount,
            'final_price': final_price,
            'origin': origin,
            'destination': destination,
            'mode': mode,
            'carrier': carrier,
            'transit_days': transit_days
        }
    
    def format_pricing_table(self, pricing: Dict) -> str:
        """
        Format pricing information as a markdown table.
        
        Args:
            pricing: Dictionary returned from calculate_dynamic_price
        
        Returns:
            Formatted markdown table string
        """
        table = f"""| Component | Amount | Percentage |
|-----------|--------|-----------|
| Base Price | ${pricing['base_price']:,.2f} | 0% |
| Capacity Surcharge | ${pricing['capacity_surcharge_amount']:,.2f} | {pricing['capacity_surcharge_pct']:.1f}% |
| Urgency Surcharge | ${pricing['urgency_surcharge_amount']:,.2f} | {pricing['urgency_surcharge_pct']:.1f}% |
| Congestion Surcharge | ${pricing['congestion_surcharge_amount']:,.2f} | {pricing['congestion_surcharge_pct']:.1f}% |
| **FINAL PRICE** | **${pricing['final_price']:,.2f}** | **+{pricing['total_surcharge_pct']:.1f}%** |

**Surcharge Reasons:**
• **Capacity:** {pricing['capacity_reason']}
• **Urgency:** {pricing['urgency_reason']}
• **Congestion:** {pricing['congestion_reason']}

**Shipment Details:**
• Route: {pricing['origin']} → {pricing['destination']}
• Mode: {pricing['mode']}
• Weight: {pricing['weight']:,.0f} kg
• Carrier: {pricing['carrier']}
• Transit Time: {pricing['transit_days']} days"""
        
        return table
