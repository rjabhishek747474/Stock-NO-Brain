/**
 * Zod Validation Schemas
 * Centralized form validation for the entire application
 */

import { z } from 'zod'

// Auth Schemas
export const loginSchema = z.object({
    email: z.string().email('Please enter a valid email address'),
    password: z.string().min(6, 'Password must be at least 6 characters'),
})

export const registerSchema = z.object({
    email: z.string().email('Please enter a valid email address'),
    password: z
        .string()
        .min(8, 'Password must be at least 8 characters')
        .regex(/[A-Z]/, 'Password must contain at least one uppercase letter')
        .regex(/[a-z]/, 'Password must contain at least one lowercase letter')
        .regex(/[0-9]/, 'Password must contain at least one number'),
    confirmPassword: z.string(),
    name: z.string().min(2, 'Name must be at least 2 characters').optional(),
}).refine((data) => data.password === data.confirmPassword, {
    message: 'Passwords do not match',
    path: ['confirmPassword'],
})

// Trading Schemas
export const orderSchema = z.object({
    symbol: z
        .string()
        .min(1, 'Symbol is required')
        .max(10, 'Symbol must be 10 characters or less')
        .transform((val) => val.toUpperCase()),
    quantity: z.coerce
        .number({ message: 'Quantity must be a number' })
        .int('Quantity must be a whole number')
        .positive('Quantity must be greater than 0')
        .max(100000, 'Quantity cannot exceed 100,000'),
    orderType: z.enum(['buy', 'sell'], {
        message: 'Please select buy or sell',
    }),
})

// Alert Schemas
export const alertSchema = z.object({
    symbol: z.string().min(1, 'Symbol is required').transform((val) => val.toUpperCase()),
    alertType: z.enum(['price_above', 'price_below', 'percent_change_up', 'percent_change_down']),
    targetValue: z.number().positive('Target value must be positive'),
    note: z.string().max(200, 'Note cannot exceed 200 characters').optional(),
})

// Watchlist Schemas
export const watchlistSchema = z.object({
    name: z.string().min(1, 'Name is required').max(50, 'Name cannot exceed 50 characters'),
    description: z.string().max(200, 'Description cannot exceed 200 characters').optional(),
})

// Type exports
export type LoginFormData = z.infer<typeof loginSchema>
export type RegisterFormData = z.infer<typeof registerSchema>
export type OrderFormData = z.infer<typeof orderSchema>
export type AlertFormData = z.infer<typeof alertSchema>
export type WatchlistFormData = z.infer<typeof watchlistSchema>
