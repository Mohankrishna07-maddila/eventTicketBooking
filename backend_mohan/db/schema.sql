-- Supabase Database Schema (Option B - Secure Auth Integration)
-- Run this script in the Supabase SQL Editor to create the tables, triggers, and relationships.

-- Drop tables if they exist
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
DROP FUNCTION IF EXISTS public.handle_new_user();
DROP TABLE IF EXISTS bookings CASCADE;
DROP TABLE IF EXISTS login_history CASCADE;
DROP TABLE IF EXISTS events CASCADE;
DROP TABLE IF EXISTS profiles CASCADE;

-- 1. Profiles Table (References auth.users, stores public metadata)
-- NOTE: password is stored as plain text in this demo/local system.
--       In production, use hashed passwords (e.g., bcrypt).
CREATE TABLE profiles (
    id UUID REFERENCES auth.users ON DELETE CASCADE PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password TEXT,                          -- plain text (demo only)
    updated_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- Automate creation of profiles when a user signs up using Supabase Auth
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS trigger AS $$
BEGIN
  INSERT INTO public.profiles (id, username, email)
  VALUES (
    new.id, 
    COALESCE(new.raw_user_meta_data->>'username', split_part(new.email, '@', 1)), 
    new.email
  );
  RETURN new;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE OR REPLACE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE PROCEDURE public.handle_new_user();

-- 2. Login History Table (Logs user logins)
CREATE TABLE login_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES profiles(id) ON DELETE CASCADE,
    login_time TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 3. Events Table
CREATE TABLE events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    event_date TIMESTAMP WITH TIME ZONE NOT NULL,
    venue VARCHAR(255) NOT NULL,
    event_type VARCHAR(100) NOT NULL CHECK (event_type IN ('Concert', 'Workshop', 'Meetup', 'Sports', 'Comedy')),
    organizer_name VARCHAR(255) NOT NULL,
    general_price DECIMAL(10, 2) NOT NULL CHECK (general_price >= 0.00),
    general_total_seats INTEGER NOT NULL CHECK (general_total_seats >= 0),
    general_available_seats INTEGER NOT NULL CHECK (general_available_seats >= 0),
    vip_price DECIMAL(10, 2) NOT NULL CHECK (vip_price >= 0.00),
    vip_total_seats INTEGER NOT NULL CHECK (vip_total_seats >= 0),
    vip_available_seats INTEGER NOT NULL CHECK (vip_available_seats >= 0),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 4. Bookings Table
CREATE TABLE bookings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES profiles(id) ON DELETE SET NULL,
    event_id UUID REFERENCES events(id) ON DELETE CASCADE,
    ticket_type VARCHAR(50) NOT NULL CHECK (ticket_type IN ('General', 'VIP')),
    tickets_count INTEGER NOT NULL CHECK (tickets_count > 0),
    total_price DECIMAL(10, 2) NOT NULL CHECK (total_price >= 0.00),
    booking_date TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);
