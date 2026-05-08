import type { Menu, MenuItem } from './menu';

export type OrderStatus = 'placed' | 'cancelled';

export interface OrderItemResponse {
  id: string;
  menuItemId: string;
  menuItemName: string;
  quantity: number;
  unitPrice: string;
}

export interface OrderResponse {
  id: string;
  menuId: string;
  totalAmount: string;
  status: OrderStatus;
  items: OrderItemResponse[];
  createdAt: string;
}

export interface TodayMenuResponse {
  menu: Menu | null;
  items: MenuItem[];
  myOrder: OrderResponse | null;
}

export interface PlaceOrderRequest {
  items: { menuItemId: string; quantity: number }[];
}

export interface MyOrderEntry {
  date: string;
  menuItemName: string;
  quantity: number;
  unitPrice: string;
  createdAt: string;
}

export interface MyOrdersResponse {
  items: MyOrderEntry[];
  totalAmount: string;
}

export interface KitchenItem {
  menuItemName: string;
  totalQuantity: number;
}

export interface KitchenListResponse {
  date: string;
  items: KitchenItem[];
}

export interface EmployeeSpending {
  userId: string;
  email: string;
  totalAmount: string;
  orderCount: number;
}

export interface TopItem {
  menuItemName: string;
  totalQuantity: number;
  totalAmount: string;
}

export interface MonthlyReportResponse {
  perEmployee: EmployeeSpending[];
  topItems: TopItem[];
  totalPortions: number;
  totalAmount: string;
}
