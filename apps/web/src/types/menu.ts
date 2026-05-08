export type MenuStatus = 'open' | 'locked';

export interface Menu {
  id: string;
  date: string;
  cutoffTime: string;
  status: MenuStatus;
  createdAt: string;
}

export interface MenuItem {
  id: string;
  menuId: string;
  name: string;
  description: string | null;
  price: string;
  availableCount: number;
}

export interface MenuDetailResponse {
  menu: Menu;
  items: MenuItem[];
}

export interface CreateMenuRequest {
  date: string;
  cutoffTime: string;
}

export interface CreateMenuItemRequest {
  name: string;
  description?: string;
  price: number;
  availableCount: number;
}
